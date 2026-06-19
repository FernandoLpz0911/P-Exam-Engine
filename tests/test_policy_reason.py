"""Tests for policy.select_next exposing the selection reason (#4-dep)."""
from datetime import datetime, timedelta, timezone

from engine.db import dao
from engine.scheduler import policy, retry, store


class TestSelectionReason:
    def test_fresh_db_reason_is_new(self, seeded_db):
        retry.clear()
        selection = policy.select_next()
        assert selection is not None
        assert selection.reason == "new"
        assert not selection.concept.prerequisites

    def test_overdue_card_reason_is_review(self, seeded_db):
        retry.clear()
        past = datetime.now(timezone.utc) - timedelta(days=2)
        cs = store.get_or_create("gp.set_theory")
        cs.reps = 2
        cs.stability = 5.0
        cs.state = "review"
        cs.last_review = past
        cs.due = past
        store.save(cs)

        selection = policy.select_next()
        assert selection is not None
        assert selection.reason == "review"

    def test_retry_queue_reason_is_retry(self, seeded_db):
        retry.clear()
        with_gen = next(c for c in dao.get_all_concepts() if c.generator is not None)
        kind = with_gen.generator["kind"]
        ask = with_gen.generator["params"]["ask"][0]
        retry.enqueue(with_gen.id, kind, ask)

        selection = policy.select_next()
        retry.clear()
        assert selection is not None
        assert selection.reason == "retry"
        assert selection.concept.id == with_gen.id

    def test_wrapper_returns_same_concept(self, seeded_db):
        retry.clear()
        selection = policy.select_next()
        concept = policy.next_concept()
        assert (selection is None and concept is None) or (
            selection.concept.id == concept.id
        )

    def test_next_endpoint_includes_reason(self, seeded_db):
        retry.clear()
        from fastapi.testclient import TestClient

        from engine.main import app

        client = TestClient(app)
        session_id = client.post("/session").json()["session_id"]
        data = client.get(f"/next?session_id={session_id}").json()
        assert data["selection_reason"] in ("new", "review", "retry")
