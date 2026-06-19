"""Tests for DKT temporal features (#3): engine.tracing.features + encoding."""
import math

import pytest
import torch

from engine.tracing.concept_index import load as load_index
from engine.tracing.dataset import encode_history, encode_sequence
from engine.tracing.features import (
    N_DKT_FEATURES,
    encode_features,
    step_features,
)
from engine.tracing.model import DKT

M = len(load_index())
WIDTH = 2 * M + N_DKT_FEATURES


class TestStepFeatures:
    def test_zero_lag_zero_attempts_is_zero(self):
        assert step_features(0.0, 0) == [0.0, 0.0]

    def test_lag_increases_first_feature(self):
        assert step_features(10.0, 0)[0] > step_features(1.0, 0)[0]

    def test_attempts_increase_second_feature(self):
        assert step_features(0.0, 20)[1] > step_features(0.0, 1)[1]

    def test_features_stay_roughly_unit_scaled(self):
        lag_feat, attempt_feat = step_features(400.0, 150)
        assert 0.0 <= lag_feat <= 1.2
        assert 0.0 <= attempt_feat <= 1.2

    def test_negative_lag_clamped(self):
        assert step_features(-5.0, 0)[0] == 0.0


class TestEncodeFeatures:
    def test_first_sight_has_zero_lag(self):
        out = encode_features([(0, 0.0)])
        assert out[0] == [0.0, 0.0]

    def test_repeat_measures_lag_from_previous(self):
        out = encode_features([(0, 0.0), (0, 5.0)])
        assert out[1][0] == pytest.approx(math.log1p(5.0) / 6.0)

    def test_attempts_count_prior_occurrences(self):
        out = encode_features([(0, 0.0), (0, 1.0), (0, 2.0)])
        assert out[0][1] == 0.0
        assert out[2][1] == pytest.approx(math.log1p(2) / 5.0)

    def test_concepts_tracked_independently(self):
        out = encode_features([(0, 0.0), (1, 0.0), (0, 10.0)])
        # concept 1's first sight is unaffected by concept 0's history
        assert out[1] == [0.0, 0.0]
        assert out[2][0] == pytest.approx(math.log1p(10.0) / 6.0)


class TestEncodingWidth:
    def test_encode_sequence_width_includes_features(self):
        x, _, _ = encode_sequence([(0, 1, 0.0), (1, 0, 1.0)], M)
        assert x.shape[1] == WIDTH

    def test_encode_history_width_and_rows(self):
        x = encode_history([(0, 1, 0.0), (1, 0, 1.0), (0, 0, 2.0)], M)
        assert x.shape == (3, WIDTH)
        assert x[0, 0].item() == 1.0  # concept 0 correct one-hot

    def test_model_accepts_feature_width(self):
        model = DKT(M, hidden=16, n_features=N_DKT_FEATURES)
        out = model(torch.zeros(1, 4, WIDTH))
        assert out.shape == (1, 4, M)
