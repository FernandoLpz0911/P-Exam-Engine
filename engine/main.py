from pydantic import BaseModel

import torch
from fastapi import FastAPI, HTTPException

from engine.db import dao
from engine.db.connection import get_connection
from engine.scheduler import policy, store

app = FastAPI(title="Exam Prep Engine", version="0.1.0")


class SessionOut(BaseModel):
    session_id: int
    started_at: str


class NextOut(BaseModel):
    item_id: int | None
    concept_id: str | None
    concept_name: str | None
    statement: str | None
    choices: list[str] | None
    message: str | None


class AnswerIn(BaseModel):
    item_id: int
    grade: int  # 1=Again 2=Hard 3=Good 4=Easy
    elapsed_ms: int = 0


class AnswerOut(BaseModel):
    is_correct: bool | None
    next_review_at: str


@app.get("/health")
def health() -> dict:
    return {
        "cuda": torch.cuda.is_available(),
        "db": _db_reachable(),
    }


@app.get("/concepts")
def get_concepts() -> dict:
    concepts = dao.get_all_concepts()
    edges = [
        {"concept_id": c.id, "prereq_id": prereq}
        for c in concepts
        for prereq in c.prerequisites
    ]
    return {
        "nodes": [
            {
                "id": c.id,
                "name": c.name,
                "category": c.category,
                "exam_weight_tier": c.exam_weight_tier,
                "summary": c.summary,
                "prerequisites": c.prerequisites,
            }
            for c in concepts
        ],
        "edges": edges,
    }


@app.post("/session", response_model=SessionOut)
def create_session() -> SessionOut:
    session_id, started_at = dao.create_session()
    return SessionOut(session_id=session_id, started_at=started_at)


@app.post("/session/{session_id}/close")
def close_session(session_id: int) -> dict:
    ended_at = dao.close_session(session_id)
    return {"ended_at": ended_at}


@app.get("/next", response_model=NextOut)
def get_next(session_id: int) -> NextOut:
    concept = policy.next_concept()
    if concept is None:
        return NextOut(
            item_id=None,
            concept_id=None,
            concept_name=None,
            statement=None,
            choices=None,
            message="No concepts due. Check back later.",
        )
    item_id = dao.log_shown(session_id, concept.id)
    return NextOut(
        item_id=item_id,
        concept_id=concept.id,
        concept_name=concept.name,
        statement=f"{concept.name} — {concept.summary or ''}",
        choices=None,
        message=None,
    )


@app.post("/answer", response_model=AnswerOut)
def post_answer(body: AnswerIn) -> AnswerOut:
    if body.grade not in (1, 2, 3, 4):
        raise HTTPException(status_code=422, detail="grade must be 1–4")

    concept_id = dao.get_interaction_concept(body.item_id)
    if concept_id is None:
        raise HTTPException(status_code=404, detail="item_id not found")

    card_state = store.get_or_create(concept_id)
    updated = store.apply_rating(card_state, body.grade)
    store.save(updated)

    dao.log_answered(
        item_id=body.item_id,
        user_answer=None,
        is_correct=None,
        grade=body.grade,
        elapsed_ms=body.elapsed_ms,
    )

    return AnswerOut(
        is_correct=None,
        next_review_at=updated.due.isoformat() if updated.due else "",
    )


def _db_reachable() -> bool:
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return True
    except Exception:
        return False
