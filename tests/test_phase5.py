"""Phase 5 tests — DKT knowledge tracing pipeline."""
from __future__ import annotations

import math
from pathlib import Path

import pytest
import torch
from fastapi.testclient import TestClient

from engine.main import app
from engine.tracing.concept_index import load as load_index
from engine.tracing.dataset import (
    build_batches,
    encode_sequence,
    load_sequences,
    train_val_split,
)
from engine.tracing.model import DKT

client = TestClient(app)

M = len(load_index())  # 44


# ── P5.2 — model shape ───────────────────────────────────────────────────────

class TestDKTModel:
    def test_output_shape(self):
        model = DKT(M)
        x = torch.zeros(2, 5, 2 * M)
        out = model(x)
        assert out.shape == (2, 5, M)

    def test_output_in_unit_interval(self):
        model = DKT(M)
        x = torch.rand(1, 10, 2 * M)
        out = model(x)
        assert out.min().item() >= 0.0
        assert out.max().item() <= 1.0

    def test_single_layer_no_dropout(self):
        model = DKT(M, hidden=64, layers=1, dropout=0.5)
        # dropout only applies when layers > 1; single-layer model is deterministic
        model.eval()
        x = torch.rand(1, 3, 2 * M)
        out1, out2 = model(x), model(x)
        assert torch.allclose(out1, out2)


# ── P5.1 — dataset encoding ───────────────────────────────────────────────────

class TestDataset:
    def test_encode_sequence_shapes(self):
        seq = [(0, 1), (1, 0), (2, 1), (3, 1)]
        x, target, t_idx = encode_sequence(seq, M)
        T = len(seq) - 1
        assert x.shape == (T, 2 * M)
        assert target.shape == (T,)
        assert t_idx.shape == (T,)

    def test_encode_correct_hot(self):
        seq = [(5, 1), (10, 0)]
        x, target, t_idx = encode_sequence(seq, M)
        # step 0 input: concept 5 correct → index 5
        assert x[0, 5].item() == 1.0
        assert x[0].sum().item() == 1.0
        # target: next step is_correct = 0
        assert target[0].item() == 0.0
        assert t_idx[0].item() == 10

    def test_encode_incorrect_hot(self):
        seq = [(3, 0), (7, 1)]
        x, _, _ = encode_sequence(seq, M)
        # step 0 input: concept 3 incorrect → index 3 + M
        assert x[0, 3 + M].item() == 1.0

    def test_train_val_split_no_leakage(self):
        seqs = [[(i % M, i % 2)] * 4 for i in range(20)]
        train_s, val_s = train_val_split(seqs, val_frac=0.2, seed=0)
        train_set = set(id(s) for s in train_s)
        val_set = set(id(s) for s in val_s)
        assert train_set.isdisjoint(val_set)
        assert len(train_s) + len(val_s) == len(seqs)

    def test_build_batches_mask(self):
        # two sequences of different length
        seqs = [[(0, 1), (1, 0), (2, 1)], [(3, 0), (4, 1)]]
        batches = build_batches(seqs, M, batch_size=4, shuffle=False)
        assert len(batches) == 1
        batch = batches[0]
        # lengths = [2, 1] (T-1 for each)
        assert batch.mask.shape[0] == 2
        assert batch.mask[0].sum().item() == 2
        assert batch.mask[1].sum().item() == 1


# ── P5.3 — training pipeline ──────────────────────────────────────────────────

class TestTrainPipeline:
    def test_train_with_synthetic(self, seeded_db):
        from engine.tracing.synthetic import seed_synthetic
        from engine.tracing.train import train
        seed_synthetic(n_sessions=10, steps_per_session=20, rng_seed=0)
        result = train(n_epochs=3, hidden=32)
        assert result["n_interactions"] == 200
        assert result["epochs_run"] == 3
        # AUC is a float (may be nan if all same class)
        assert result["val_auc"] is not None

    def test_train_too_few_sequences(self, seeded_db):
        from engine.tracing.train import train
        # no interactions → not enough sequences
        result = train(n_epochs=3)
        assert result["epochs_run"] == 0
        assert "error" in result

    def test_checkpoint_saved(self, seeded_db, tmp_path, monkeypatch):
        from engine.tracing import train as train_mod
        ckpt_dir = tmp_path / "checkpoints"
        ckpt_dir.mkdir()
        monkeypatch.setattr(train_mod, "CHECKPOINT_DIR", ckpt_dir)
        best = ckpt_dir / "dkt_best.pt"
        monkeypatch.setattr(train_mod, "_BEST_CHECKPOINT", best)
        monkeypatch.setattr(train_mod, "_TRAIN_LOG", ckpt_dir / "log.jsonl")

        from engine.tracing.synthetic import seed_synthetic
        seed_synthetic(n_sessions=8, steps_per_session=20, rng_seed=1)
        train_mod.train(n_epochs=2, hidden=16)
        assert best.exists()
        ckpt = torch.load(best, map_location="cpu", weights_only=True)
        assert "model_state" in ckpt
        assert ckpt["n_concepts"] == M


# ── P5.4 — inference ─────────────────────────────────────────────────────────

class TestInference:
    def test_predict_returns_all_concepts(self, seeded_db, tmp_path, monkeypatch):
        from engine.tracing import train as train_mod, infer as infer_mod
        ckpt_dir = tmp_path / "checkpoints"
        ckpt_dir.mkdir()
        best = ckpt_dir / "dkt_best.pt"
        monkeypatch.setattr(train_mod, "CHECKPOINT_DIR", ckpt_dir)
        monkeypatch.setattr(train_mod, "_BEST_CHECKPOINT", best)
        monkeypatch.setattr(train_mod, "_TRAIN_LOG", ckpt_dir / "log.jsonl")
        monkeypatch.setattr(infer_mod, "_BEST_CHECKPOINT", best)

        from engine.tracing.synthetic import seed_synthetic
        seed_synthetic(n_sessions=8, steps_per_session=20, rng_seed=2)
        train_mod.train(n_epochs=2, hidden=16)

        from engine.tracing.infer import predict
        idx = load_index()
        history = [(cid, True) for cid in list(idx.keys())[:5]]
        preds = predict(history)
        assert preds is not None
        assert len(preds) == M
        for v in preds.values():
            assert 0.0 <= v <= 1.0

    def test_predict_no_checkpoint_returns_none(self, tmp_path, monkeypatch):
        from engine.tracing import infer as infer_mod
        monkeypatch.setattr(infer_mod, "_BEST_CHECKPOINT", tmp_path / "none.pt")
        from engine.tracing.infer import predict
        assert predict([("uv.exponential", True)]) is None

    def test_predict_empty_history_returns_none(self):
        from engine.tracing.infer import predict
        assert predict([]) is None


# ── P5.5 — /train endpoint ────────────────────────────────────────────────────

class TestTrainEndpoint:
    def test_train_endpoint_not_enough_data(self, seeded_db):
        resp = client.post("/train")
        assert resp.status_code == 200
        data = resp.json()
        assert data["epochs_run"] == 0
        assert data["error"] is not None

    def test_train_endpoint_with_data(self, seeded_db):
        from engine.tracing.synthetic import seed_synthetic
        seed_synthetic(n_sessions=10, steps_per_session=20)
        resp = client.post("/train", params={"n_epochs": 2})
        # /train doesn't expose n_epochs param yet — that's fine, just check 200
        assert resp.status_code == 200
        data = resp.json()
        assert "n_interactions" in data
        assert "dkt_active" in data


# ── P5.6 — /dkt/status endpoint ──────────────────────────────────────────────

class TestDKTStatus:
    def test_status_below_gate(self, seeded_db):
        resp = client.get("/dkt/status")
        assert resp.status_code == 200
        data = resp.json()
        assert data["dkt_active"] is False
        assert data["n_interactions"] == 0
        assert "dkt_min_interactions" in data

    def test_state_endpoint(self, seeded_db):
        resp = client.get("/state")
        assert resp.status_code == 200
        data = resp.json()
        assert "states" in data
        assert len(data["states"]) == M
        for s in data["states"]:
            assert "concept_id" in s
            assert "reps" in s


# ── P5.7 — synthetic data ────────────────────────────────────────────────────

class TestSyntheticData:
    def test_seed_inserts_correct_count(self, seeded_db):
        from engine.tracing.synthetic import seed_synthetic
        n = seed_synthetic(n_sessions=5, steps_per_session=10)
        assert n == 50

    def test_sequences_loadable_after_seed(self, seeded_db):
        from engine.tracing.synthetic import seed_synthetic
        seed_synthetic(n_sessions=5, steps_per_session=10)
        seqs = load_sequences()
        assert len(seqs) >= 1
        for s in seqs:
            assert len(s) >= 2
            for idx, correct in s:
                assert 0 <= idx < M
                assert correct in (0, 1)
