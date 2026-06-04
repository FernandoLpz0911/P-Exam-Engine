from __future__ import annotations

from datetime import datetime, timezone

from engine.db import dao
from engine.db.dao import Concept
from engine.scheduler import mastery, store
from engine.scheduler.fsrs_core import retrievability
from engine.scheduler.store import CardState


def next_concept() -> Concept | None:
    """Select the highest-priority concept for the next study item.

    Priority order:
      1. Overdue review cards — ranked by elapsed / stability (most forgotten first)
         weighted by exam_weight_tier.
      2. New/frontier concepts — ranked by exam_weight_tier.

    Returns None when everything is due in the future.
    """
    concepts = dao.get_all_concepts()
    available = mastery.unlocked_concepts(concepts)
    if not available:
        return None

    now = datetime.now(timezone.utc)
    overdue: list[tuple[float, Concept]] = []
    frontier: list[tuple[int, Concept]] = []

    for concept in available:
        cs = store.get_or_create(concept.id)
        if cs.reps == 0:
            frontier.append((concept.exam_weight_tier, concept))
        elif cs.due is not None and cs.due <= now:
            score = _urgency(cs, now) * concept.exam_weight_tier
            overdue.append((score, concept))

    if overdue:
        return max(overdue, key=lambda x: x[0])[1]
    if frontier:
        return max(frontier, key=lambda x: x[0])[1]
    return None


def _urgency(cs: CardState, now: datetime) -> float:
    """How urgently a card needs review: 1 - R(elapsed, S), capped at 1."""
    if cs.stability is None or cs.stability <= 0:
        return 1.0
    elapsed = (now - cs.due).total_seconds() / 86400 if cs.due else 0.0
    r = retrievability(elapsed + (cs.stability or 1.0), cs.stability)
    return max(0.0, 1.0 - r)
