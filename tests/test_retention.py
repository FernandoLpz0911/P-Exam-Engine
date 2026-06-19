"""Tests for exam-date-aware FSRS retention (engine.scheduler.retention)."""
from datetime import datetime, timezone

import pytest

from engine.config import (
    RETENTION_FAR,
    RETENTION_NEAR,
    RETENTION_RAMP_DAYS,
    TARGET_RETENTION,
)
from engine.scheduler import store
from engine.scheduler.retention import days_until_exam, target_retention


class TestDaysUntilExam:
    def test_none_when_unset(self):
        assert days_until_exam(exam_date=None) is None

    def test_none_when_malformed(self):
        assert days_until_exam(exam_date="not-a-date") is None

    def test_future_date_is_positive(self):
        ref = datetime(2026, 1, 1, tzinfo=timezone.utc)
        assert days_until_exam(reference=ref, exam_date="2026-01-31") == 30.0

    def test_past_date_is_negative(self):
        ref = datetime(2026, 1, 31, tzinfo=timezone.utc)
        assert days_until_exam(reference=ref, exam_date="2026-01-01") == -30.0

    def test_same_day_is_zero(self):
        ref = datetime(2026, 6, 18, 23, 0, tzinfo=timezone.utc)
        assert days_until_exam(reference=ref, exam_date="2026-06-18") == 0.0


class TestTargetRetention:
    def test_none_returns_flat_default(self):
        assert target_retention(None) == TARGET_RETENTION

    def test_far_returns_breadth_retention(self):
        assert target_retention(RETENTION_RAMP_DAYS) == RETENTION_FAR
        assert target_retention(RETENTION_RAMP_DAYS + 100) == RETENTION_FAR

    def test_exam_day_returns_consolidation_retention(self):
        assert target_retention(0) == RETENTION_NEAR

    def test_past_exam_clamps_to_near(self):
        assert target_retention(-5) == RETENTION_NEAR

    def test_midpoint_interpolates(self):
        mid = target_retention(RETENTION_RAMP_DAYS / 2)
        assert mid == pytest.approx((RETENTION_FAR + RETENTION_NEAR) / 2)

    def test_monotonic_more_days_lower_retention(self):
        retentions = [target_retention(d) for d in range(0, int(RETENTION_RAMP_DAYS) + 1)]
        assert retentions == sorted(retentions, reverse=True)


class TestSchedulerIntegration:
    def _graduated_card(self) -> store.CardState:
        now = datetime.now(timezone.utc)
        return store.CardState(
            concept_id="x",
            stability=20.0,
            difficulty=5.0,
            last_review=now,
            due=now,
            reps=20,
            state="review",
        )

    def test_near_exam_schedules_shorter_interval_than_far(self, monkeypatch):
        card = self._graduated_card()

        monkeypatch.setattr(store, "days_until_exam", lambda: 1000.0)
        far = store.apply_rating(card, 3)

        monkeypatch.setattr(store, "days_until_exam", lambda: 0.0)
        near = store.apply_rating(card, 3)

        far_interval = (far.due - far.last_review).total_seconds()
        near_interval = (near.due - near.last_review).total_seconds()
        assert far_interval > near_interval

    def test_no_exam_date_still_schedules(self, monkeypatch):
        card = self._graduated_card()
        monkeypatch.setattr(store, "days_until_exam", lambda: None)
        updated = store.apply_rating(card, 3)
        assert updated.due is not None
        assert updated.reps == 21
