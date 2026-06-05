"""Phase 7 tests — readiness model, charts, journal."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from engine.main import app

client = TestClient(app)


# ── P7.1 — readiness formula ──────────────────────────────────────────────────

class TestReadinessFormula:
    def test_cold_start_is_low(self, seeded_db):
        from engine.db import dao
        from engine.analytics.readiness import compute_readiness
        concepts = dao.get_all_concepts()
        score, _ = compute_readiness(concepts, None)
        # all concepts at FSRS cold-start prior (0.3) → score should be ~0.3
        assert 0.0 <= score <= 0.5

    def test_perfect_p_correct_gives_high_score(self, seeded_db):
        from engine.db import dao
        from engine.analytics.readiness import compute_readiness
        concepts = dao.get_all_concepts()
        p_correct = {c.id: 1.0 for c in concepts}
        score, _ = compute_readiness(concepts, p_correct)
        assert score > 0.95

    def test_zero_p_correct_gives_zero(self, seeded_db):
        from engine.db import dao
        from engine.analytics.readiness import compute_readiness
        concepts = dao.get_all_concepts()
        p_correct = {c.id: 0.0 for c in concepts}
        score, _ = compute_readiness(concepts, p_correct)
        assert score == 0.0

    def test_score_in_unit_interval(self, seeded_db):
        from engine.db import dao
        from engine.analytics.readiness import compute_readiness
        import random
        rng = random.Random(42)
        concepts = dao.get_all_concepts()
        p_correct = {c.id: rng.random() for c in concepts}
        score, _ = compute_readiness(concepts, p_correct)
        assert 0.0 <= score <= 1.0

    def test_detail_has_all_categories(self, seeded_db):
        from engine.db import dao
        from engine.analytics.readiness import compute_readiness
        concepts = dao.get_all_concepts()
        _, detail = compute_readiness(concepts, None)
        cats = {c.category for c in concepts}
        for cat in cats:
            assert cat in detail

    def test_detail_concept_list_nonempty(self, seeded_db):
        from engine.db import dao
        from engine.analytics.readiness import compute_readiness
        concepts = dao.get_all_concepts()
        _, detail = compute_readiness(concepts, None)
        for cat_data in detail.values():
            assert len(cat_data["concepts"]) > 0


# ── P7.2 — snapshot persistence ──────────────────────────────────────────────

class TestSnapshots:
    def test_save_and_retrieve(self, seeded_db):
        from engine.analytics.readiness import save_snapshot, get_snapshots
        save_snapshot(0.55, {"general": {"score": 0.55}})
        snaps = get_snapshots()
        assert len(snaps) >= 1
        assert snaps[-1]["score"] == 0.55

    def test_multiple_snapshots_ordered(self, seeded_db):
        from engine.analytics.readiness import save_snapshot, get_snapshots
        for s in [0.3, 0.5, 0.7]:
            save_snapshot(s, {})
        snaps = get_snapshots()
        scores = [s["score"] for s in snaps]
        assert scores == [0.3, 0.5, 0.7]


# ── P7.3 — charts return PNG bytes ────────────────────────────────────────────

class TestCharts:
    def test_timeline_empty(self):
        from engine.analytics.charts import readiness_over_time
        png = readiness_over_time([])
        assert png[:4] == b'\x89PNG'

    def test_timeline_with_data(self):
        from engine.analytics.charts import readiness_over_time
        snaps = [
            {"taken_at": "2026-01-01T00:00:00+00:00", "score": 0.3},
            {"taken_at": "2026-02-01T00:00:00+00:00", "score": 0.5},
            {"taken_at": "2026-03-01T00:00:00+00:00", "score": 0.65},
        ]
        png = readiness_over_time(snaps)
        assert len(png) > 5000
        assert png[:4] == b'\x89PNG'

    def test_category_mastery_chart(self):
        from engine.analytics.charts import category_mastery
        detail = {
            "general": {"score": 0.4, "band_weight": 0.135, "concepts": []},
            "univariate": {"score": 0.65, "band_weight": 0.435, "concepts": []},
        }
        png = category_mastery(detail)
        assert png[:4] == b'\x89PNG'

    def test_predicted_vs_actual_empty(self):
        from engine.analytics.charts import predicted_vs_actual
        png = predicted_vs_actual([])
        assert png[:4] == b'\x89PNG'

    def test_predicted_vs_actual_with_data(self):
        from engine.analytics.charts import predicted_vs_actual
        exams = [
            {"taken_at": "2026-01-10T00:00:00", "score": 0.62, "predicted": 0.58},
            {"taken_at": "2026-02-10T00:00:00", "score": 0.71, "predicted": 0.69},
        ]
        png = predicted_vs_actual(exams)
        assert png[:4] == b'\x89PNG'


# ── P7.4 — journal & sample exam ─────────────────────────────────────────────

class TestJournal:
    def test_journal_stats_zero(self, seeded_db):
        from engine.db.dao import get_journal_stats
        stats = get_journal_stats()
        assert stats["total_answered"] == 0
        assert stats["accuracy"] == 0.0

    def test_log_sample_exam(self, seeded_db):
        from engine.db.dao import log_sample_exam, get_sample_exams
        row_id = log_sample_exam(score=0.68, n_questions=30, predicted=0.60)
        assert isinstance(row_id, int)
        exams = get_sample_exams()
        assert any(e["id"] == row_id for e in exams)
        exam = next(e for e in exams if e["id"] == row_id)
        assert exam["score"] == 0.68
        assert exam["predicted"] == 0.60

    def test_journal_stats_after_interactions(self, seeded_db):
        from engine.tracing.synthetic import seed_synthetic
        from engine.db.dao import get_journal_stats
        seed_synthetic(n_sessions=3, steps_per_session=10)
        stats = get_journal_stats()
        assert stats["total_answered"] == 30
        assert stats["sessions_completed"] == 3
        assert 0.0 <= stats["accuracy"] <= 1.0


# ── Endpoint tests ────────────────────────────────────────────────────────────

class TestReadinessEndpoints:
    def test_readiness_endpoint(self, seeded_db):
        resp = client.get("/readiness?snapshot=false")
        assert resp.status_code == 200
        data = resp.json()
        assert "score" in data
        assert 0.0 <= data["score"] <= 1.0
        assert "detail" in data
        assert "dkt_active" in data

    def test_readiness_snapshot_persists(self, seeded_db):
        client.get("/readiness?snapshot=true")
        resp = client.get("/readiness/history")
        assert resp.status_code == 200
        assert len(resp.json()["snapshots"]) >= 1

    def test_chart_timeline_returns_png(self, seeded_db):
        resp = client.get("/readiness/chart/timeline")
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "image/png"
        assert resp.content[:4] == b'\x89PNG'

    def test_chart_category_returns_png(self, seeded_db):
        resp = client.get("/readiness/chart/category")
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "image/png"

    def test_chart_pva_returns_png(self, seeded_db):
        resp = client.get("/readiness/chart/predicted-vs-actual")
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "image/png"

    def test_post_sample_exam(self, seeded_db):
        resp = client.post("/sample-exam", json={
            "score": 0.72, "n_questions": 30, "notes": "practice"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "id" in data

    def test_journal_endpoint(self, seeded_db):
        resp = client.get("/journal")
        assert resp.status_code == 200
        data = resp.json()
        assert "stats" in data
        assert "sample_exams" in data
        assert "recent_readiness" in data
