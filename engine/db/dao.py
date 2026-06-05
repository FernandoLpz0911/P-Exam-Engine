from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone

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


def create_session() -> tuple[int, str]:
    """Create a new study session. Returns (session_id, started_at ISO string)."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO session (started_at) VALUES (?)", (now,)
        )
        return cursor.lastrowid, now


def close_session(session_id: int) -> str:
    """Mark a session as ended. Returns ended_at ISO string."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            "UPDATE session SET ended_at = ? WHERE id = ?", (now, session_id)
        )
    return now


def log_shown(
    session_id: int,
    concept_id: str,
    seed: int = 0,
    problem_kind: str = "placeholder",
    params_json: str = "{}",
    correct_answer: str = "N/A",
) -> int:
    """Insert an interaction row when a problem is served. Returns item_id."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO interaction
                (session_id, concept_id, seed, problem_kind, params_json,
                 correct_answer, shown_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (session_id, concept_id, seed, problem_kind, params_json, correct_answer, now),
        )
        return cursor.lastrowid


def log_answered(
    item_id: int,
    user_answer: str | None,
    is_correct: bool | None,
    grade: int,
    elapsed_ms: int,
) -> None:
    """Update an interaction row when the student answers."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE interaction
            SET user_answer = ?, is_correct = ?, grade = ?, elapsed_ms = ?, answered_at = ?
            WHERE id = ?
            """,
            (
                user_answer,
                int(is_correct) if is_correct is not None else None,
                grade,
                elapsed_ms,
                now,
                item_id,
            ),
        )


def get_interaction_concept(item_id: int) -> str | None:
    """Return the concept_id for a given interaction id."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT concept_id FROM interaction WHERE id = ?", (item_id,)
        ).fetchone()
    return row["concept_id"] if row else None


def get_interaction_correct_answer(item_id: int) -> str | None:
    """Return the stored correct_answer for a given interaction id."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT correct_answer FROM interaction WHERE id = ?", (item_id,)
        ).fetchone()
    return row["correct_answer"] if row else None


def get_interaction_details(item_id: int) -> dict | None:
    """Return problem_kind and params dict for a given interaction id."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT problem_kind, params_json FROM interaction WHERE id = ?",
            (item_id,),
        ).fetchone()
    if row is None:
        return None
    return {
        "problem_kind": row["problem_kind"],
        "params": json.loads(row["params_json"]),
    }


def get_interaction_history(limit: int = 1000) -> list[tuple[str, bool]]:
    """Return recent (concept_id, is_correct) pairs for DKT inference, oldest first."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT concept_id, is_correct FROM interaction
            WHERE is_correct IS NOT NULL
            ORDER BY id DESC LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [(row["concept_id"], bool(row["is_correct"])) for row in reversed(rows)]


def count_answered_interactions() -> int:
    """Return total number of answered interactions (for DKT gate check)."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS n FROM interaction WHERE is_correct IS NOT NULL"
        ).fetchone()
    return row["n"] if row else 0
