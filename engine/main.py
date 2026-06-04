import torch
from fastapi import FastAPI

from engine.db import dao
from engine.db.connection import get_connection

app = FastAPI(title="Exam Prep Engine", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {
        "cuda": _cuda_available(),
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


def _cuda_available() -> bool:
    return torch.cuda.is_available()


def _db_reachable() -> bool:
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return True
    except Exception:
        return False
