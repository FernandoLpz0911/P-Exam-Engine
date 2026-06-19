"""Tests for the learning-effectiveness endpoints (#C2) + readiness projection."""
import json

import pytest
from fastapi.testclient import TestClient

from engine.analytics.readiness import project_readiness
from engine.db import dao
from engine.generation.base import generate
from engine.main import app

client = TestClient(app)


class TestProjectReadiness:
    def test_too_few_points_returns_none(self):
        assert project_readiness([(0.0, 0.4)], 5) is None

    def test_flat_time_returns_none(self):
        assert project_readiness([(2.0, 0.4), (2.0, 0.6)], 5) is None

    def test_linear_extrapolation(self):
        points = [(0.0, 0.4), (1.0, 0.5), (2.0, 0.6)]
        assert project_readiness(points, days_ahead=2) == pytest.approx(0.8, abs=1e-6)

    def test_projection_clamped_to_unit_interval(self):
        points = [(0.0, 0.8), (1.0, 0.95)]
        assert project_readiness(points, days_ahead=100) == 1.0


class TestExamStatus:
    def test_shape_without_exam_date(self, seeded_db):
        data = client.get("/exam/status").json()
        assert data["exam_date"] is None
        assert data["days_until_exam"] is None
        assert data["projected_readiness"] is None
        assert data["on_track"] is False
        assert data["pass_readiness"] == pytest.approx(0.70)


class TestTodayPlan:
    def test_fresh_db_plan(self, seeded_db):
        data = client.get("/plan/today").json()
        assert data["due_now"] == 0
        assert data["new_available"] >= 1
        assert data["new_budget_remaining"] == 5
        assert data["answered_today"] == 0
        assert data["streak_days"] == 0

    def test_plan_updates_after_activity(self, seeded_db):
        _log_wrong_answer()
        data = client.get("/plan/today").json()
        assert data["answered_today"] == 1
        assert data["streak_days"] == 1
        assert data["new_introduced_today"] == 1


class TestMistakes:
    def test_empty_without_mistakes(self, seeded_db):
        data = client.get("/mistakes").json()
        assert data["total"] == 0
        assert data["groups"] == []

    def test_groups_wrong_answer_by_tag(self, seeded_db):
        _log_wrong_answer()
        data = client.get("/mistakes").json()
        assert data["total"] == 1
        assert len(data["groups"]) == 1
        group = data["groups"][0]
        assert group["count"] == 1
        assert group["note"]
        assert len(group["concepts"]) == 1


def _log_wrong_answer() -> None:
    """Insert one deliberately-wrong answered interaction for a generated problem."""
    concept = next(c for c in dao.get_all_concepts() if c.generator is not None)
    spec = concept.generator
    ask = spec["params"]["ask"][0]
    problem = generate(spec["kind"], ask, spec["params"], seed=123)
    session_id, _ = dao.create_session()
    item_id = dao.log_shown(
        session_id,
        concept.id,
        123,
        f"{spec['kind']}:{ask}",
        json.dumps(problem.params),
        f"{problem.correct_answer:.4f}",
    )
    dao.log_answered(item_id, "-987654.0", is_correct=False, grade=1, elapsed_ms=1000)
