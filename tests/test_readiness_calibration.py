"""Tests for readiness calibration against logged sample exams (#4)."""
import pytest

from engine.analytics.readiness import (
    apply_calibration,
    calibrated_readiness,
    fit_calibration,
)
from engine.db import dao


class TestFitCalibration:
    def test_too_few_points_returns_none(self):
        assert fit_calibration([(0.5, 0.6), (0.7, 0.8)]) is None

    def test_ignores_missing_values(self):
        points = [(0.5, 0.6), (None, 0.7), (0.8, None)]
        assert fit_calibration(points) is None

    def test_no_spread_returns_none(self):
        points = [(0.5, 0.6), (0.5, 0.7), (0.5, 0.8)]
        assert fit_calibration(points) is None

    def test_recovers_known_line(self):
        # actual = 0.5 * predicted + 0.1
        points = [(0.2, 0.2), (0.4, 0.3), (0.6, 0.4), (0.8, 0.5)]
        slope, intercept = fit_calibration(points)
        assert slope == pytest.approx(0.5, abs=1e-6)
        assert intercept == pytest.approx(0.1, abs=1e-6)


class TestApplyCalibration:
    def test_none_params_is_identity(self):
        assert apply_calibration(0.42, None) == 0.42

    def test_applies_line(self):
        assert apply_calibration(0.6, (0.5, 0.1)) == pytest.approx(0.4)

    def test_clamps_to_unit_interval(self):
        assert apply_calibration(0.9, (2.0, 0.5)) == 1.0
        assert apply_calibration(0.1, (1.0, -0.5)) == 0.0


class TestCalibratedReadinessIntegration:
    def test_identity_without_enough_exams(self, seeded_db):
        out = calibrated_readiness(0.5)
        assert out["calibrated"] == 0.5
        assert out["slope"] is None
        assert out["n_points"] == 0

    def test_calibrates_after_logging_exams(self, seeded_db):
        # actual ≈ 0.5 * predicted + 0.1
        for predicted, score in [(0.2, 0.2), (0.4, 0.3), (0.6, 0.4), (0.8, 0.5)]:
            dao.log_sample_exam(score=score, predicted=predicted)
        out = calibrated_readiness(0.6)
        assert out["n_points"] == 4
        assert out["slope"] == pytest.approx(0.5, abs=1e-6)
        assert out["calibrated"] == pytest.approx(0.4, abs=1e-4)
