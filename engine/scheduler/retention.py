"""Exam-date-aware FSRS target retention.

Far from the exam, a lower target retention lengthens review intervals so more
of the syllabus is covered per unit time (breadth). As the exam approaches,
retention rises so learned material is consolidated instead of relearned. With
no exam date configured, the flat TARGET_RETENTION applies.
"""
from __future__ import annotations

from datetime import date, datetime, timezone

from engine.config import (
    EXAM_DATE,
    RETENTION_FAR,
    RETENTION_NEAR,
    RETENTION_RAMP_DAYS,
    TARGET_RETENTION,
)


def days_until_exam(
    reference: datetime | None = None,
    exam_date: str | None = EXAM_DATE,
) -> float | None:
    """Whole days from `reference` (default now, UTC) to the exam.

    Returns None when no valid exam date is set, and may be negative once the
    exam date has passed.
    """
    if not exam_date:
        return None
    try:
        exam = date.fromisoformat(exam_date)
    except ValueError:
        return None
    ref = (reference or datetime.now(timezone.utc)).date()
    return float((exam - ref).days)


def target_retention(days_to_exam: float | None) -> float:
    """Desired FSRS retention for a review given days remaining to the exam.

    None        → flat TARGET_RETENTION (no exam date set).
    ≥ ramp days → RETENTION_FAR (schedule for breadth).
    ≤ 0 days    → RETENTION_NEAR (schedule for consolidation).
    in between  → linear interpolation from FAR up to NEAR.
    """
    if days_to_exam is None:
        return TARGET_RETENTION
    if days_to_exam >= RETENTION_RAMP_DAYS:
        return RETENTION_FAR
    if days_to_exam <= 0:
        return RETENTION_NEAR
    progress_to_exam = 1.0 - days_to_exam / RETENTION_RAMP_DAYS
    return RETENTION_FAR + progress_to_exam * (RETENTION_NEAR - RETENTION_FAR)
