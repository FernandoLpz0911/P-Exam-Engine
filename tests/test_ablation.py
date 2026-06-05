"""P7.6 — Ablation tests."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from engine.main import app

client = TestClient(app)


class TestAblation:
    def test_returns_both_curves(self, seeded_db):
        from engine.analytics.ablation import run_ablation
        result = run_ablation(
            n_warmup_sessions=5, n_warmup_steps=10,
            n_trial_steps=20, hidden=16, n_epochs=3, seed=0,
        )
        assert "fsrs_only" in result
        assert "dkt_hybrid" in result
        assert result["n_warmup_interactions"] == 50
        assert len(result["fsrs_only"]) == 20
        assert len(result["dkt_hybrid"]) == 20

    def test_readiness_increases_over_steps(self, seeded_db):
        from engine.analytics.ablation import run_ablation
        result = run_ablation(
            n_warmup_sessions=5, n_warmup_steps=10,
            n_trial_steps=40, hidden=16, n_epochs=3, seed=1,
        )
        fsrs = result["fsrs_only"]
        # skill improves monotonically → readiness should trend upward
        assert fsrs[-1]["readiness"] >= fsrs[0]["readiness"]

    def test_each_step_has_required_keys(self, seeded_db):
        from engine.analytics.ablation import run_ablation
        result = run_ablation(
            n_warmup_sessions=4, n_warmup_steps=8,
            n_trial_steps=10, hidden=16, n_epochs=2, seed=2,
        )
        for entry in result["fsrs_only"] + result["dkt_hybrid"]:
            assert "step" in entry
            assert "readiness" in entry
            assert "concept_id" in entry
            assert 0.0 <= entry["readiness"] <= 1.0

    def test_warmup_auc_is_float(self, seeded_db):
        from engine.analytics.ablation import run_ablation
        result = run_ablation(
            n_warmup_sessions=5, n_warmup_steps=10,
            n_trial_steps=10, hidden=16, n_epochs=3, seed=3,
        )
        auc = result["warmup_val_auc"]
        assert isinstance(auc, float)

    def test_same_rng_seed_both_policies(self, seeded_db):
        """Both policies start from same skill level — only selection differs."""
        from engine.analytics.ablation import run_ablation
        result = run_ablation(
            n_warmup_sessions=4, n_warmup_steps=8,
            n_trial_steps=10, hidden=16, n_epochs=2, seed=7,
        )
        # Policies may differ in which concept they pick each step
        fsrs_concepts = [e["concept_id"] for e in result["fsrs_only"]]
        dkt_concepts = [e["concept_id"] for e in result["dkt_hybrid"]]
        # They won't necessarily pick identical sequences (that's the point)
        assert len(fsrs_concepts) == len(dkt_concepts) == 10


class TestAblationChart:
    def test_chart_returns_png(self):
        from engine.analytics.charts import ablation_comparison
        fsrs = [{"step": i, "readiness": 0.3 + i * 0.001} for i in range(1, 51)]
        dkt  = [{"step": i, "readiness": 0.3 + i * 0.0015} for i in range(1, 51)]
        png = ablation_comparison(fsrs, dkt)
        assert png[:4] == b'\x89PNG'
        assert len(png) > 5000

    def test_chart_empty_data(self):
        from engine.analytics.charts import ablation_comparison
        png = ablation_comparison([], [])
        assert png[:4] == b'\x89PNG'


class TestAblationEndpoint:
    def test_ablation_endpoint(self, seeded_db):
        resp = client.post(
            "/ablation",
            params={
                "n_warmup_sessions": 4, "n_warmup_steps": 8,
                "n_trial_steps": 10, "n_epochs": 2, "seed": 0,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "fsrs_only" in data
        assert "dkt_hybrid" in data
