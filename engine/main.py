"""FastAPI application — HTTP entry point for all engine services.

Connects the scheduler (FSRS), problem generator, feedback composer, DKT
inference, readiness scoring, and mock-exam grading behind a single REST API.
"""
import json
import math
import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import numpy as np
import torch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from engine.analytics import charts
from engine.analytics import readiness as readiness_mod
from engine.config import (
    DIFFICULTY_ACCURACY_WINDOW,
    DIFFICULTY_MIN_ACCURACY,
    DIFFICULTY_TIER2_REPS,
    DIFFICULTY_TIER3_REPS,
    DKT_MIN_AUC,
    DKT_MIN_INTERACTIONS,
    EXAM_DATE,
    NEW_CONCEPTS_PER_DAY,
    PASS_READINESS,
)
from engine.db import dao
from engine.db.connection import get_connection, init_db
from engine.feedback.compose import compose_feedback
from engine.feedback.solve import solve as _solve
from engine.generation.base import Problem, generate, pick_ask
from engine.generation.difficulty import filter_asks, max_tier_for_progress
from engine.scheduler import mastery, policy, retry, store
from engine.tracing import infer as dkt_infer
from engine.tracing.train import train as dkt_train


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Exam Prep Engine", version="0.1.0", lifespan=_lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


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
    is_new_concept: bool = False
    selection_reason: str | None = None


class AnswerIn(BaseModel):
    item_id: int
    user_answer: str = ""
    grade: int | None = None
    elapsed_ms: int = 0


class AnswerOut(BaseModel):
    is_correct: bool | None
    correct_answer: str | None
    note: str | None = None
    solution_steps: list[str] = []
    next_review_at: str


@app.get("/health")
def health() -> dict:
    """Liveness check. Returns CUDA availability and DB connectivity."""
    return {
        "cuda": torch.cuda.is_available(),
        "db": _db_reachable(),
    }


@app.get("/concepts")
def get_concepts() -> dict:
    """Return all concept nodes and prerequisite edges."""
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


@app.get("/concept/{concept_id}")
def get_concept(concept_id: str) -> dict:
    """Return concept metadata and theory content."""
    concept = dao.get_concept(concept_id)
    if concept is None:
        raise HTTPException(status_code=404, detail="concept not found")
    return {
        "id": concept.id,
        "name": concept.name,
        "category": concept.category,
        "exam_weight_tier": concept.exam_weight_tier,
        "summary": concept.summary,
        "prerequisites": concept.prerequisites,
        "theory_md": concept.theory_md,
    }


@app.post("/session", response_model=SessionOut)
def create_session() -> SessionOut:
    """Open a new study session."""
    session_id, started_at = dao.create_session()
    return SessionOut(session_id=session_id, started_at=started_at)


@app.post("/session/{session_id}/close")
def close_session(session_id: int) -> dict:
    """Mark a session ended."""
    ended_at = dao.close_session(session_id)
    return {"ended_at": ended_at}


@app.get("/next", response_model=NextOut)
def get_next(session_id: int) -> NextOut:
    """Select next concept via FSRS policy (DKT-weighted when active) and serve a problem."""
    weakness: dict[str, float] | None = None
    if dkt_infer.dkt_is_active():
        history = dao.get_interaction_history_timed()
        preds = dkt_infer.predict(history)
        if preds:
            weakness = {cid: 1.0 - p for cid, p in preds.items()}
    selection = policy.select_next(weakness=weakness)
    if selection is None:
        return NextOut(
            item_id=None,
            concept_id=None,
            concept_name=None,
            statement=None,
            choices=None,
            message="No concepts due. Check back later.",
        )

    concept = selection.concept
    reason = selection.reason
    card_state = store.get_or_create(concept.id)
    is_new_concept = card_state.reps == 0

    if concept.generator is not None:
        gen_spec = concept.generator
        max_tier = max_tier_for_progress(
            card_state.reps,
            dao.get_concept_accuracy(concept.id, DIFFICULTY_ACCURACY_WINDOW),
            DIFFICULTY_TIER2_REPS,
            DIFFICULTY_TIER3_REPS,
            DIFFICULTY_MIN_ACCURACY,
        )
        eligible = filter_asks(
            gen_spec["kind"], gen_spec["params"]["ask"], max_tier
        )
        ask = pick_ask(eligible)
        item_id, problem = _generate_and_log(session_id, concept.id, gen_spec, ask)
        return NextOut(
            item_id=item_id,
            concept_id=concept.id,
            concept_name=concept.name,
            statement=problem.statement,
            choices=problem.choices,
            message=None,
            is_new_concept=is_new_concept,
            selection_reason=reason,
        )

    # Concepts without a generator are served as plain "review this" prompts.
    item_id = dao.log_shown(session_id, concept.id)
    return NextOut(
        item_id=item_id,
        concept_id=concept.id,
        concept_name=concept.name,
        statement=(
            f"{concept.name} — "
            f"{concept.summary or '(review this concept)'}"
        ),
        choices=None,
        message=None,
        is_new_concept=is_new_concept,
        selection_reason=reason,
    )


@app.post("/answer", response_model=AnswerOut)
def post_answer(body: AnswerIn) -> AnswerOut:
    """Grade an answer, update the FSRS card, return deterministic feedback."""
    concept_id = dao.get_interaction_concept(body.item_id)
    if concept_id is None:
        raise HTTPException(status_code=404, detail="item_id not found")

    correct_answer_str = dao.get_interaction_correct_answer(body.item_id)

    if body.grade is not None:
        if body.grade not in (1, 2, 3, 4):
            raise HTTPException(
                status_code=422, detail="grade must be 1–4"
            )
        grade = body.grade
        is_correct = None
    elif correct_answer_str and correct_answer_str != "N/A":
        is_correct = _grade_answer(body.user_answer, correct_answer_str)
        grade = 3 if is_correct else 1
    else:
        is_correct = None
        grade = 3

    card_state = store.get_or_create(concept_id)
    updated = store.apply_rating(card_state, grade)
    store.save(updated)

    dao.log_answered(
        item_id=body.item_id,
        user_answer=body.user_answer or None,
        is_correct=is_correct,
        grade=grade,
        elapsed_ms=body.elapsed_ms,
    )

    note: str | None = None
    steps: list[str] = []
    details = dao.get_interaction_details(body.item_id)
    if details and ":" in details["problem_kind"]:
        kind, ask = details["problem_kind"].split(":", 1)
        fb = compose_feedback(
            kind, ask, details["params"], body.user_answer, is_correct
        )
        note = fb["note"]
        steps = fb["solution_steps"]
        if is_correct is False:
            retry.enqueue(concept_id, kind, ask)

    return AnswerOut(
        is_correct=is_correct,
        correct_answer=correct_answer_str,
        note=note,
        solution_steps=steps,
        next_review_at=updated.due.isoformat() if updated.due else "",
    )


class HintOut(BaseModel):
    hint_steps: list[str]
    total: int


@app.get("/hint/{item_id}", response_model=HintOut)
def get_hint(item_id: int) -> HintOut:
    """Return all solution steps except the final answer — for in-question scaffolding."""
    details = dao.get_interaction_details(item_id)
    if not details or ":" not in details["problem_kind"]:
        raise HTTPException(status_code=404, detail="No hint available for this item")
    kind, ask = details["problem_kind"].split(":", 1)
    solved = _solve(kind, ask, details["params"])
    # Never reveal last step — it contains the final numerical answer
    hint_steps = solved.steps[:-1] if len(solved.steps) > 1 else []
    return HintOut(hint_steps=hint_steps, total=len(hint_steps))


class SolutionOut(BaseModel):
    steps: list[str]
    correct_answer: str | None


@app.get("/solution/{item_id}", response_model=SolutionOut)
def get_solution(item_id: int) -> SolutionOut:
    """Return the full worked solution for an item without grading — for cold-attempt review."""
    details = dao.get_interaction_details(item_id)
    if not details or ":" not in details["problem_kind"]:
        raise HTTPException(status_code=404, detail="No solution available for this item")
    kind, ask = details["problem_kind"].split(":", 1)
    solved = _solve(kind, ask, details["params"])
    correct_answer = dao.get_interaction_correct_answer(item_id)
    return SolutionOut(steps=solved.steps, correct_answer=correct_answer)


class TrainOut(BaseModel):
    val_auc: float | None
    best_epoch: int | None
    n_interactions: int
    epochs_run: int
    checkpoint_path: str | None
    dkt_active: bool
    error: str | None = None


@app.post("/train", response_model=TrainOut)
def post_train() -> TrainOut:
    result = dkt_train()
    return TrainOut(
        val_auc=_finite_or_none(result.get("val_auc")),
        best_epoch=result.get("best_epoch"),
        n_interactions=result["n_interactions"],
        epochs_run=result["epochs_run"],
        checkpoint_path=result.get("checkpoint_path"),
        dkt_active=dkt_infer.dkt_is_active(),
        error=result.get("error"),
    )


@app.post("/dkt/pretrain")
def post_pretrain() -> dict:
    """Pretrain DKT on synthetic data so it can contribute before real data accrues."""
    from engine.tracing.pretrain import pretrain
    result = pretrain()
    return {**result, "dkt_active": dkt_infer.dkt_is_active()}


@app.get("/state")
def get_state() -> dict:
    """Return FSRS card state for every concept (for the dashboard)."""
    concepts = dao.get_all_concepts()
    states = []
    for concept in concepts:
        card_state = store.get_or_create(concept.id)
        states.append({
            "concept_id": concept.id,
            "concept_name": concept.name,
            "reps": card_state.reps,
            "lapses": card_state.lapses,
            "stability": card_state.stability,
            "due": card_state.due.isoformat() if card_state.due else None,
            "state": card_state.state,
        })
    return {"states": states}


@app.get("/dkt/status")
def get_dkt_status() -> dict:
    """Return DKT gate status and checkpoint metadata."""
    n = dao.count_answered_interactions()
    meta = dkt_infer.checkpoint_meta()
    return {
        "n_interactions": n,
        "dkt_min_interactions": DKT_MIN_INTERACTIONS,
        "dkt_min_auc": DKT_MIN_AUC,
        "checkpoint": meta,
        "dkt_active": dkt_infer.dkt_is_active(),
    }


class SampleExamIn(BaseModel):
    score: float
    n_questions: int | None = None
    passing_score: float = 0.70
    notes: str | None = None


@app.get("/readiness")
def get_readiness(snapshot: bool = True) -> dict:
    """Compute current readiness score. Optionally persist a snapshot."""
    concepts = dao.get_all_concepts()
    p_correct: dict[str, float] | None = None
    if dkt_infer.dkt_is_active():
        history = dao.get_interaction_history_timed()
        p_correct = dkt_infer.predict(history)

    score, detail = readiness_mod.compute_readiness(concepts, p_correct)

    if snapshot:
        readiness_mod.save_snapshot(score, detail)

    return {
        "score": score,
        "dkt_active": p_correct is not None,
        "detail": detail,
        "calibration": readiness_mod.calibrated_readiness(score),
    }


@app.get("/readiness/history")
def get_readiness_history() -> dict:
    return {"snapshots": readiness_mod.get_snapshots()}


@app.get("/readiness/chart/timeline")
def get_chart_timeline() -> object:
    from fastapi.responses import Response
    snapshots = readiness_mod.get_snapshots()
    png = charts.readiness_over_time(snapshots)
    return Response(content=png, media_type="image/png")


@app.get("/readiness/chart/category")
def get_chart_category() -> object:
    from fastapi.responses import Response
    concepts = dao.get_all_concepts()
    p_correct: dict[str, float] | None = None
    if dkt_infer.dkt_is_active():
        history = dao.get_interaction_history_timed()
        p_correct = dkt_infer.predict(history)
    _, detail = readiness_mod.compute_readiness(concepts, p_correct)
    png = charts.category_mastery(detail)
    return Response(content=png, media_type="image/png")


@app.get("/readiness/chart/predicted-vs-actual")
def get_chart_pva() -> object:
    from fastapi.responses import Response
    exams = dao.get_sample_exams()
    png = charts.predicted_vs_actual(exams)
    return Response(content=png, media_type="image/png")


@app.post("/sample-exam")
def post_sample_exam(body: SampleExamIn) -> dict:
    """Record sample exam, tagging current readiness prediction."""
    predicted: float | None = None
    if dkt_infer.dkt_is_active():
        history = dao.get_interaction_history_timed()
        p_correct = dkt_infer.predict(history)
        if p_correct:
            concepts = dao.get_all_concepts()
            score, _ = readiness_mod.compute_readiness(concepts, p_correct)
            predicted = score

    row_id = dao.log_sample_exam(
        score=body.score,
        n_questions=body.n_questions,
        passing_score=body.passing_score,
        predicted=predicted,
        notes=body.notes,
    )
    return {"id": row_id, "predicted": predicted}


@app.get("/journal")
def get_journal() -> dict:
    """Auto-generated study journal from interaction + sample exam logs."""
    stats = dao.get_journal_stats()
    exams = dao.get_sample_exams()
    snapshots = readiness_mod.get_snapshots(limit=10)
    return {
        "stats": stats,
        "sample_exams": exams,
        "recent_readiness": snapshots,
    }


@app.get("/analytics/timing")
def get_timing() -> list[dict]:
    """Per-concept average response time, sorted slowest first."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT concept_id,
                   COUNT(*) AS n,
                   AVG(elapsed_ms) AS avg_ms,
                   SUM(CASE WHEN elapsed_ms > 360000 THEN 1 ELSE 0 END) AS n_over
            FROM interaction
            WHERE elapsed_ms IS NOT NULL AND elapsed_ms > 0
              AND user_answer IS NOT NULL
            GROUP BY concept_id
            ORDER BY avg_ms DESC
            """
        ).fetchall()
    concepts = {c.id: c.name for c in dao.get_all_concepts()}
    return [
        {
            "concept_id": r["concept_id"],
            "concept_name": concepts.get(r["concept_id"], r["concept_id"]),
            "avg_s": round(r["avg_ms"] / 1000, 1),
            "n_answered": r["n"],
            "pct_over_target": (
                round(r["n_over"] / r["n"] * 100, 1) if r["n"] > 0 else 0.0
            ),
        }
        for r in rows
    ]


class MockExamAnswerIn(BaseModel):
    item_id: int
    user_answer: str = ""


class MockExamGradeIn(BaseModel):
    session_id: int
    answers: list[MockExamAnswerIn]
    elapsed_s: int = 0


@app.post("/mock-exam/start")
def start_mock_exam(n: int = 30) -> dict:
    """Generate n SOA-weighted problems and return session_id + problem list."""
    session_id, _ = dao.create_session()
    concepts = [c for c in dao.get_all_concepts() if c.generator is not None]

    by_cat: dict[str, list] = {
        "general": [], "univariate": [], "multivariate": []
    }
    for c in concepts:
        if c.category in by_cat:
            by_cat[c.category].append(c)

    n_gen = round(n * 0.135)
    n_uni = round(n * 0.435)
    n_mul = n - n_gen - n_uni

    rng = np.random.default_rng(secrets.randbelow(2 ** 31))

    def _sample(pool: list, k: int) -> list:
        if not pool:
            return []
        weights = np.array(
            [float(c.exam_weight_tier) for c in pool], dtype=float
        )
        weights /= weights.sum()
        idx = rng.choice(len(pool), size=k, replace=True, p=weights)
        return [pool[i] for i in idx]

    selected = (
        _sample(by_cat["general"], n_gen)
        + _sample(by_cat["univariate"], n_uni)
        + _sample(by_cat["multivariate"], n_mul)
    )
    rng.shuffle(selected)

    problems = []
    for concept in selected:
        gen_spec = concept.generator
        ask = pick_ask(gen_spec["params"]["ask"])
        item_id, problem = _generate_and_log(session_id, concept.id, gen_spec, ask)
        problems.append({
            "item_id": item_id,
            "concept_id": concept.id,
            "concept_name": concept.name,
            "category": concept.category,
            "statement": problem.statement,
            "choices": problem.choices,
        })

    return {"session_id": session_id, "problems": problems}


@app.post("/mock-exam/grade")
def grade_mock_exam(body: MockExamGradeIn) -> dict:
    """Grade all answers. Logs a sample-exam row. Returns score + breakdown."""
    by_category: dict[str, dict] = {}
    results = []

    for ans in body.answers:
        correct_str = dao.get_interaction_correct_answer(ans.item_id)
        concept_id = dao.get_interaction_concept(ans.item_id)
        is_correct = _grade_answer(ans.user_answer, correct_str or "")

        dao.log_answered(
            item_id=ans.item_id,
            user_answer=ans.user_answer or None,
            is_correct=is_correct,
            grade=3 if is_correct else 1,
            elapsed_ms=0,
        )

        concept = dao.get_concept(concept_id or "")
        cat = concept.category if concept else "unknown"
        if cat not in by_category:
            by_category[cat] = {"correct": 0, "total": 0}
        by_category[cat]["total"] += 1
        if is_correct:
            by_category[cat]["correct"] += 1

        results.append({
            "item_id": ans.item_id,
            "correct_answer": correct_str,
            "user_answer": ans.user_answer,
            "is_correct": is_correct,
            "concept_id": concept_id,
        })

    n_total = len(results)
    n_correct = sum(1 for r in results if r["is_correct"])
    score = round(n_correct / n_total, 4) if n_total else 0.0

    dao.log_sample_exam(
        score=score,
        n_questions=n_total,
        passing_score=0.70,
        notes=f"Timed mock exam — {body.elapsed_s}s",
    )
    dao.close_session(body.session_id)

    return {
        "score": score,
        "n_correct": n_correct,
        "n_total": n_total,
        "elapsed_s": body.elapsed_s,
        "by_category": by_category,
        "results": results,
    }


@app.post("/ablation")
def post_ablation(
    n_warmup_sessions: int = 15,
    n_warmup_steps: int = 25,
    n_trial_steps: int = 300,
    n_epochs: int = 30,
    seed: int = 42,
) -> dict:
    """Run ablation study. Returns FSRS-only vs DKT-hybrid curves."""
    from engine.analytics.ablation import run_ablation
    return run_ablation(
        n_warmup_sessions=n_warmup_sessions,
        n_warmup_steps=n_warmup_steps,
        n_trial_steps=n_trial_steps,
        n_epochs=n_epochs,
        seed=seed,
    )


@app.post("/ablation/chart")
def post_ablation_chart() -> object:
    """Run ablation and return comparison PNG directly."""
    from fastapi.responses import Response

    from engine.analytics.ablation import run_ablation
    result = run_ablation()
    png = charts.ablation_comparison(
        result["fsrs_only"], result["dkt_hybrid"]
    )
    return Response(content=png, media_type="image/png")


@app.get("/exam/status")
def get_exam_status() -> dict:
    """Exam countdown plus a readiness projection against the pass threshold."""
    from engine.scheduler.retention import days_until_exam

    days = days_until_exam()
    snapshots = readiness_mod.get_snapshots()
    points: list[tuple[float, float]] = []
    for snap in snapshots:
        try:
            t = datetime.fromisoformat(snap["taken_at"]).timestamp() / 86400.0
        except (ValueError, TypeError):
            continue
        points.append((t, snap["score"]))

    current = snapshots[-1]["score"] if snapshots else None
    projected = (
        readiness_mod.project_readiness(points, days) if days is not None else None
    )
    return {
        "exam_date": EXAM_DATE,
        "days_until_exam": days,
        "current_readiness": current,
        "projected_readiness": projected,
        "pass_readiness": PASS_READINESS,
        "on_track": projected is not None and projected >= PASS_READINESS,
    }


@app.get("/plan/today")
def get_today_plan() -> dict:
    """Today's study plan: due reviews, remaining new-concept budget, and streak."""
    available = mastery.unlocked_concepts(dao.get_all_concepts())
    now = datetime.now(timezone.utc)
    due_now = 0
    new_available = 0
    for concept in available:
        card_state = store.get_or_create(concept.id)
        if card_state.reps == 0:
            new_available += 1
        elif card_state.due is not None and card_state.due <= now:
            due_now += 1

    new_today = dao.count_new_concepts_today()
    return {
        "due_now": due_now,
        "new_available": new_available,
        "new_introduced_today": new_today,
        "new_budget_remaining": max(0, NEW_CONCEPTS_PER_DAY - new_today),
        "answered_today": dao.count_answered_today(),
        "streak_days": dao.get_study_streak(),
    }


@app.get("/mistakes")
def get_mistakes(limit: int = 100) -> dict:
    """Recent wrong answers grouped by misconception tag, for targeted review."""
    from engine.feedback.misconceptions import get_note, identify_tag

    groups: dict[str, dict] = {}
    for mistake in dao.get_recent_mistakes(limit):
        if ":" not in mistake["problem_kind"]:
            continue
        kind, ask = mistake["problem_kind"].split(":", 1)
        try:
            solved = _solve(kind, ask, mistake["params"])
            user_val = (
                float(mistake["user_answer"]) if mistake["user_answer"] else float("nan")
            )
            tag = identify_tag(kind, ask, mistake["params"], user_val, solved.answer)
        except Exception:
            tag = "generic"
        group = groups.setdefault(
            tag, {"tag": tag, "note": get_note(tag), "count": 0, "concepts": []}
        )
        group["count"] += 1
        if mistake["concept_id"] not in group["concepts"]:
            group["concepts"].append(mistake["concept_id"])

    grouped = sorted(groups.values(), key=lambda g: g["count"], reverse=True)
    return {"groups": grouped, "total": sum(g["count"] for g in grouped)}


def _format_answer(value: object) -> str:
    """Format a generated answer: 4-decimal float for numerics, str otherwise."""
    return f"{value:.4f}" if isinstance(value, (int, float)) else str(value)


def _generate_and_log(
    session_id: int, concept_id: str, gen_spec: dict, ask: str
) -> tuple[int, Problem]:
    """Generate one problem for (kind, ask), log it as shown, return (item_id, problem)."""
    problem_seed = secrets.randbelow(2**31)
    problem = generate(gen_spec["kind"], ask, gen_spec["params"], problem_seed)
    item_id = dao.log_shown(
        session_id=session_id,
        concept_id=concept_id,
        seed=problem_seed,
        problem_kind=f"{gen_spec['kind']}:{ask}",
        params_json=json.dumps(problem.params),
        correct_answer=_format_answer(problem.correct_answer),
    )
    return item_id, problem


def _finite_or_none(value: float | None) -> float | None:
    """Collapse None and NaN to None; pass finite floats through unchanged."""
    if value is None or math.isnan(value):
        return None
    return value


def _grade_answer(
    user_answer: str,
    correct_answer: str,
    tolerance: float = 1e-4,
) -> bool:
    """Exact string match (MC) or float within tolerance (numeric)."""
    if user_answer.strip() == correct_answer.strip():
        return True
    try:
        return abs(float(user_answer) - float(correct_answer)) <= tolerance
    except ValueError:
        return False


def _db_reachable() -> bool:
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return True
    except Exception:
        return False
