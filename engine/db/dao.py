from __future__ import annotations

import json
from dataclasses import dataclass

from engine.db.connection import get_connection


@dataclass
class Concept:
    id: str
    name: str
    category: str
    exam_weight_tier: int
    summary: str | None
    generator: dict | None
    prerequisites: list[str]


def get_all_concepts() -> list[Concept]:
    """Return all concepts with their prerequisite lists. Two queries total."""
    with get_connection() as conn:
        concept_rows = conn.execute("SELECT * FROM concept ORDER BY id").fetchall()
        prereq_rows = conn.execute("SELECT * FROM concept_prereq").fetchall()

    prereqs: dict[str, list[str]] = {}
    for row in prereq_rows:
        prereqs.setdefault(row["concept_id"], []).append(row["prereq_id"])

    return [
        Concept(
            id=row["id"],
            name=row["name"],
            category=row["category"],
            exam_weight_tier=row["exam_weight_tier"],
            summary=row["summary"],
            generator=json.loads(row["generator_json"]) if row["generator_json"] else None,
            prerequisites=prereqs.get(row["id"], []),
        )
        for row in concept_rows
    ]


def get_concept(concept_id: str) -> Concept | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM concept WHERE id = ?", (concept_id,)
        ).fetchone()
        if row is None:
            return None
        prereq_rows = conn.execute(
            "SELECT prereq_id FROM concept_prereq WHERE concept_id = ?",
            (concept_id,),
        ).fetchall()

    return Concept(
        id=row["id"],
        name=row["name"],
        category=row["category"],
        exam_weight_tier=row["exam_weight_tier"],
        summary=row["summary"],
        generator=json.loads(row["generator_json"]) if row["generator_json"] else None,
        prerequisites=[r["prereq_id"] for r in prereq_rows],
    )
