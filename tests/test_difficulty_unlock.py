"""Tests for accuracy-gated difficulty ladder (#5)."""
from engine.db import dao
from engine.generation.difficulty import max_tier_for_progress

TIER2, TIER3, MIN_ACC = 3, 6, 0.6


def _tier(reps, accuracy):
    return max_tier_for_progress(reps, accuracy, TIER2, TIER3, MIN_ACC)


class TestMaxTierForProgress:
    def test_below_tier2_always_tier1(self):
        assert _tier(0, None) == 1
        assert _tier(2, 1.0) == 1

    def test_tier3_reps_with_high_accuracy_unlocks_tier3(self):
        assert _tier(6, 0.9) == 3

    def test_tier3_reps_with_low_accuracy_held_one_tier_back(self):
        assert _tier(6, 0.3) == 2

    def test_tier3_reps_with_no_history_held_back(self):
        assert _tier(6, None) == 2

    def test_tier2_reps_with_high_accuracy_unlocks_tier2(self):
        assert _tier(3, 0.8) == 2

    def test_tier2_reps_with_low_accuracy_drops_to_tier1(self):
        assert _tier(3, 0.2) == 1

    def test_accuracy_exactly_at_threshold_grants_ceiling(self):
        assert _tier(6, MIN_ACC) == 3

    def test_never_below_tier1(self):
        assert _tier(3, 0.0) >= 1


class TestConceptAccuracy:
    def _answer(self, session_id, concept_id, correct):
        item_id = dao.log_shown(session_id, concept_id, correct_answer="1.0000")
        dao.log_answered(item_id, "1.0000", correct, 3 if correct else 1, 1000)

    def test_none_without_history(self, seeded_db):
        assert dao.get_concept_accuracy("gp.set_theory") is None

    def test_fraction_correct(self, seeded_db):
        sid, _ = dao.create_session()
        for correct in (True, True, False, True):
            self._answer(sid, "gp.set_theory", correct)
        assert dao.get_concept_accuracy("gp.set_theory") == 0.75

    def test_window_limits_to_recent(self, seeded_db):
        sid, _ = dao.create_session()
        for correct in (False, False, True, True):  # last 2 correct
            self._answer(sid, "gp.set_theory", correct)
        assert dao.get_concept_accuracy("gp.set_theory", window=2) == 1.0

    def test_other_concepts_excluded(self, seeded_db):
        sid, _ = dao.create_session()
        self._answer(sid, "gp.combinatorics", False)
        self._answer(sid, "gp.set_theory", True)
        assert dao.get_concept_accuracy("gp.set_theory") == 1.0
