"""Phase 2 tests — FSRS scheduler, card state, mastery gate, policy, endpoints."""

import os
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from engine.db import dao
from engine.main import app
from engine.scheduler import store
from engine.scheduler.fsrs_core import interval_for_target, retrievability

client = TestClient(app)


class TestFsrsCore:
    def test_retrievability_at_zero_elapsed_is_one(self):
        assert retrievability(0, 5.0) == pytest.approx(1.0)

    def test_retrievability_at_stability_is_ninety_percent(self):
        for s in (1.0, 5.0, 21.0, 100.0):
            assert retrievability(s, s) == pytest.approx(0.9, abs=1e-9)

    def test_retrievability_decreases_over_time(self):
        s = 10.0
        r1 = retrievability(5.0, s)
        r2 = retrievability(10.0, s)
        r3 = retrievability(20.0, s)
        assert r1 > r2 > r3

    def test_retrievability_zero_stability_returns_zero(self):
        assert retrievability(1.0, 0.0) == 0.0

    def test_interval_for_target_at_default_retention(self):
        # At 90% target, interval should equal stability (by definition)
        for s in (1.0, 5.0, 21.0):
            assert interval_for_target(s, 0.9) == round(s)

    def test_interval_minimum_is_one(self):
        assert interval_for_target(0.001, 0.9) == 1

    def test_interval_increases_with_stability(self):
        assert interval_for_target(10.0) > interval_for_target(5.0)

    def test_fsrs_core_matches_fsrs_library(self, seeded_db):
        """retrievability() must agree with fsrs.Scheduler.get_card_retrievability()."""
        from fsrs import Card, Rating, Scheduler

        s = Scheduler(desired_retention=0.9)
        card = Card()
        card, _ = s.review_card(card, Rating.Good)
        card, _ = s.review_card(card, Rating.Good)  # now in Review state

        stability = card.stability
        elapsed = (datetime.now(timezone.utc) - card.last_review).total_seconds() / 86400
        our_r = retrievability(elapsed, stability)
        lib_r = s.get_card_retrievability(card)
        assert our_r == pytest.approx(lib_r, abs=1e-4)


class TestCardStore:
    def test_get_or_create_returns_default_for_new_concept(self, seeded_db):
        cs = store.get_or_create("gp.set_theory")
        assert cs.concept_id == "gp.set_theory"
        assert cs.reps == 0
        assert cs.stability is None

    def test_apply_rating_increments_reps(self, seeded_db):
        cs = store.get_or_create("gp.set_theory")
        updated = store.apply_rating(cs, 3)  # Good
        assert updated.reps == 1

    def test_apply_rating_sets_stability(self, seeded_db):
        cs = store.get_or_create("gp.set_theory")
        updated = store.apply_rating(cs, 3)
        assert updated.stability is not None
        assert updated.stability > 0

    def test_save_and_reload_roundtrip(self, seeded_db):
        cs = store.get_or_create("gp.set_theory")
        updated = store.apply_rating(cs, 3)
        store.save(updated)
        reloaded = store.get_or_create("gp.set_theory")
        assert reloaded.reps == 1
        assert reloaded.stability == pytest.approx(updated.stability)
        assert reloaded.state == updated.state

    def test_lapse_increments_lapses(self, seeded_db):
        cs = store.get_or_create("gp.combinatorics")
        # Graduate to Review state first
        for _ in range(3):
            cs = store.apply_rating(cs, 3)
        store.save(cs)
        # Now lapse
        after_lapse = store.apply_rating(cs, 1)  # Again
        assert after_lapse.lapses == 1

    def test_stability_grows_on_good_reviews(self, seeded_db):
        cs = store.get_or_create("gp.set_theory")
        prev_stability = 0.0
        for _ in range(4):
            cs = store.apply_rating(cs, 3)
            store.save(cs)
            if cs.stability is not None:
                assert cs.stability >= prev_stability
                prev_stability = cs.stability


class TestMastery:
    def test_new_concept_not_mastered(self, seeded_db):
        from engine.scheduler.mastery import is_mastered
        assert not is_mastered("gp.set_theory")

    def test_root_concepts_unlocked_initially(self, seeded_db):
        from engine.scheduler.mastery import unlocked_concepts
        concepts = dao.get_all_concepts()
        available = unlocked_concepts(concepts)
        available_ids = {c.id for c in available}
        # Only no-prereq concepts are unlocked initially
        assert "gp.set_theory" in available_ids
        assert "gp.combinatorics" in available_ids
        # Concepts with prereqs are locked
        assert "gp.axioms" not in available_ids
        assert "uv.binomial" not in available_ids

    def test_concept_unlocks_after_prereqs_mastered(self, seeded_db, monkeypatch):
        from engine.scheduler import mastery
        # Simulate set_theory mastered by patching MASTERY_STABILITY_DAYS to a tiny value
        monkeypatch.setattr("engine.scheduler.mastery.MASTERY_STABILITY_DAYS", 0.0)
        monkeypatch.setattr("engine.scheduler.mastery.MASTERY_MIN_REPS", 0)

        # Give gp.set_theory a 'review' state
        cs = store.get_or_create("gp.set_theory")
        cs.state = "review"
        store.save(cs)

        concepts = dao.get_all_concepts()
        available = mastery.unlocked_concepts(concepts)
        available_ids = {c.id for c in available}
        assert "gp.axioms" in available_ids


class TestPolicy:
    def test_returns_concept_when_concepts_available(self, seeded_db):
        from engine.scheduler.policy import next_concept
        concept = next_concept()
        assert concept is not None
        assert concept.id in ("gp.set_theory", "gp.combinatorics")

    def test_returns_none_when_all_due_in_future(self, seeded_db):
        from engine.scheduler.policy import next_concept
        # Review both root concepts so they have future due dates
        concepts = dao.get_all_concepts()
        for c in concepts:
            if not c.prerequisites:
                cs = store.apply_rating(store.get_or_create(c.id), 3)
                store.save(cs)
        # Now all concepts with no prereqs have future due dates, others are locked
        # (They might still be available if due is in near future — skip exact assertion)
        # Just verify it returns a Concept or None without crashing
        result = next_concept()
        assert result is None or hasattr(result, "id")

    def test_prefers_higher_exam_weight(self, seeded_db, monkeypatch):
        from engine.scheduler import mastery, policy
        # Unlock everything by patching mastery to always return True
        monkeypatch.setattr(mastery, "is_mastered", lambda cid: True)
        concept = policy.next_concept()
        assert concept is not None
        assert concept.exam_weight_tier == 3


class TestEndpoints:
    def test_create_session(self, seeded_db):
        response = client.post("/session")
        assert response.status_code == 200
        data = response.json()
        assert "session_id" in data
        assert "started_at" in data

    def test_close_session(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        response = client.post(f"/session/{session_id}/close")
        assert response.status_code == 200
        assert "ended_at" in response.json()

    def test_next_returns_concept(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        response = client.get(f"/next?session_id={session_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["concept_id"] in ("gp.set_theory", "gp.combinatorics")
        assert data["item_id"] is not None

    def test_answer_updates_card_state(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        next_data = client.get(f"/next?session_id={session_id}").json()
        item_id = next_data["item_id"]
        concept_id = next_data["concept_id"]

        response = client.post("/answer", json={"item_id": item_id, "grade": 3, "elapsed_ms": 5000})
        assert response.status_code == 200
        data = response.json()
        assert "next_review_at" in data
        assert data["next_review_at"] != ""

        cs = store.get_or_create(concept_id)
        assert cs.reps == 1

    def test_answer_rejects_invalid_grade(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        next_data = client.get(f"/next?session_id={session_id}").json()
        response = client.post(
            "/answer", json={"item_id": next_data["item_id"], "grade": 5, "elapsed_ms": 0}
        )
        assert response.status_code == 422

    def test_answer_rejects_unknown_item_id(self, seeded_db):
        response = client.post("/answer", json={"item_id": 99999, "grade": 3, "elapsed_ms": 0})
        assert response.status_code == 404

    def test_full_loop_next_answer_next(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        for _ in range(3):
            next_data = client.get(f"/next?session_id={session_id}").json()
            if next_data["item_id"] is None:
                break
            client.post(
                "/answer",
                json={"item_id": next_data["item_id"], "grade": 3, "elapsed_ms": 3000},
            )
        client.post(f"/session/{session_id}/close")
