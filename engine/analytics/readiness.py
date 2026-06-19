"""P7.1 — Readiness score: DKT P(correct) × category bands × tiers → 0–1.

Formula (from KNOWLEDGE_TRACING_DKT.md §5):
    readiness = Σ_category  band_weight(c) ·
                  (Σ_{c in cat} tier_weight(c) · P_correct(c) /
                   Σ_{c in cat} tier_weight(c))

When DKT is inactive, falls back to FSRS retrievability per concept.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np

from engine.config import READINESS_MIN_CALIBRATION_POINTS
from engine.db.connection import get_connection
from engine.db.dao import Concept

# SOA Exam P weight band midpoints per category
BAND_WEIGHT: dict[str, float] = {
    "general": 0.135,       # midpoint of [0.10, 0.17]
    "univariate": 0.435,    # midpoint of [0.40, 0.47]
    "multivariate": 0.435,  # midpoint of [0.40, 0.47]
}


def _fsrs_p_correct(concept_id: str) -> float:
    """FSRS-based P(correct) fallback when DKT is inactive."""
    from engine.scheduler import store
    from engine.scheduler.fsrs_core import retrievability

    cs = store.get_or_create(concept_id)
    if cs.reps == 0 or cs.stability is None or cs.stability <= 0:
        return 0.3  # cold-start prior
    if cs.due is None:
        return 0.5
    now = datetime.now(timezone.utc)
    elapsed = max(0.0, (now - cs.due).total_seconds() / 86400)
    return float(retrievability(elapsed + cs.stability, cs.stability))


def compute_readiness(
    concepts: list[Concept],
    p_correct: dict[str, float] | None = None,
) -> tuple[float, dict]:
    """Compute the readiness score (0–1) and per-category detail.

    Args:
        concepts:  all Concept objects (from dao.get_all_concepts())
        p_correct: {concept_id: probability} from DKT inference; if None,
                   falls back to FSRS retrievability per concept.

    Returns:
        (score, detail) where detail = {category: {score, weight, concepts: [...]}}
    """
    by_cat: dict[str, list[Concept]] = {}
    for c in concepts:
        by_cat.setdefault(c.category, []).append(c)

    total_weight = sum(BAND_WEIGHT.get(cat, 0.0) for cat in by_cat)
    if total_weight <= 0:
        return 0.0, {}

    detail: dict = {}
    readiness = 0.0

    for cat, cat_concepts in by_cat.items():
        band_w = BAND_WEIGHT.get(cat, 0.0)
        if band_w == 0.0:
            continue

        tier_sum = sum(c.exam_weight_tier for c in cat_concepts)
        if tier_sum == 0:
            continue

        cat_score = 0.0
        concept_detail = []
        for c in cat_concepts:
            if p_correct is not None:
                p = p_correct.get(c.id, 0.5)
            else:
                p = _fsrs_p_correct(c.id)
            cat_score += c.exam_weight_tier * p
            concept_detail.append({"id": c.id, "name": c.name, "p_correct": round(p, 4)})

        cat_score /= tier_sum
        readiness += (band_w / total_weight) * cat_score
        detail[cat] = {
            "score": round(cat_score, 4),
            "band_weight": band_w,
            "concepts": concept_detail,
        }

    return round(readiness, 4), detail


def fit_calibration(
    points: list[tuple[float | None, float | None]],
) -> tuple[float, float] | None:
    """Least-squares line mapping raw readiness → observed exam score.

    `points` are (predicted_readiness, actual_score) pairs from logged sample
    exams. Returns (slope, intercept), or None when there are too few usable
    points or the predictions have no spread to fit a line through.
    """
    usable = [(p, a) for p, a in points if p is not None and a is not None]
    if len(usable) < READINESS_MIN_CALIBRATION_POINTS:
        return None
    xs = [p for p, _ in usable]
    ys = [a for _, a in usable]
    if max(xs) - min(xs) < 1e-6:
        return None
    slope, intercept = np.polyfit(xs, ys, 1)
    return float(slope), float(intercept)


def apply_calibration(raw: float, params: tuple[float, float] | None) -> float:
    """Map a raw readiness score through the calibration line, clamped to [0, 1]."""
    if params is None:
        return raw
    slope, intercept = params
    return float(min(1.0, max(0.0, slope * raw + intercept)))


def calibrated_readiness(raw: float) -> dict:
    """Remap a raw readiness score onto observed exam outcomes.

    Returns {raw, calibrated, n_points, slope, intercept}. Before enough sample
    exams are logged, calibrated == raw and slope/intercept are None.
    """
    from engine.db.dao import get_sample_exams

    exams = get_sample_exams()
    points = [(e.get("predicted"), e.get("score")) for e in exams]
    params = fit_calibration(points)
    return {
        "raw": round(raw, 4),
        "calibrated": round(apply_calibration(raw, params), 4),
        "n_points": sum(1 for p, a in points if p is not None and a is not None),
        "slope": params[0] if params else None,
        "intercept": params[1] if params else None,
    }


def project_readiness(
    points: list[tuple[float, float]],
    days_ahead: float,
) -> float | None:
    """Linearly extrapolate readiness `days_ahead` past the last snapshot.

    `points` are (time_days, score) in time order. Returns the clamped projection,
    or None with fewer than two points or no spread in time.
    """
    if len(points) < 2:
        return None
    xs = np.array([t for t, _ in points], dtype=float)
    ys = np.array([s for _, s in points], dtype=float)
    if xs.max() - xs.min() < 1e-9:
        return None
    slope, intercept = np.polyfit(xs, ys, 1)
    projected = slope * (xs.max() + days_ahead) + intercept
    return float(min(1.0, max(0.0, projected)))


def save_snapshot(score: float, detail: dict) -> int:
    """Persist a readiness snapshot. Returns the new row id."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO readiness_snapshot (taken_at, score, detail_json) VALUES (?, ?, ?)",
            (now, score, json.dumps(detail)),
        )
        return cur.lastrowid


def get_snapshots(limit: int = 200) -> list[dict]:
    """Return recent readiness snapshots (oldest first)."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, taken_at, score FROM readiness_snapshot "
            "ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [{"id": r["id"], "taken_at": r["taken_at"], "score": r["score"]}
            for r in reversed(rows)]
