"""Tests for DKT pretraining + the pretrained-bypasses-gate behaviour (#2)."""
import torch

from engine.tracing import infer as infer_mod
from engine.tracing.concept_index import load as load_index
from engine.tracing.features import N_DKT_FEATURES
from engine.tracing.model import DKT

M = len(load_index())


def _write_checkpoint(path, *, pretrained: bool, val_auc: float) -> None:
    model = DKT(M, hidden=8, n_features=N_DKT_FEATURES)
    torch.save(
        {
            "epoch": -1,
            "val_auc": val_auc,
            "n_concepts": M,
            "hidden": 8,
            "layers": 1,
            "dropout": 0.2,
            "n_features": N_DKT_FEATURES,
            "pretrained": pretrained,
            "model_state": model.state_dict(),
        },
        path,
    )


class TestActivationGate:
    def test_pretrained_bypasses_interaction_gate(self, seeded_db, tmp_path, monkeypatch):
        ckpt = tmp_path / "dkt.pt"
        _write_checkpoint(ckpt, pretrained=True, val_auc=0.99)
        monkeypatch.setattr(infer_mod, "_BEST_CHECKPOINT", ckpt)
        monkeypatch.setattr("engine.config.DKT_MIN_AUC", 0.5)
        # zero real interactions, yet a good pretrained checkpoint is active
        assert infer_mod.dkt_is_active() is True

    def test_non_pretrained_respects_interaction_gate(self, seeded_db, tmp_path, monkeypatch):
        ckpt = tmp_path / "dkt.pt"
        _write_checkpoint(ckpt, pretrained=False, val_auc=0.99)
        monkeypatch.setattr(infer_mod, "_BEST_CHECKPOINT", ckpt)
        monkeypatch.setattr("engine.config.DKT_MIN_AUC", 0.5)
        # data-fitted checkpoint with no interactions stays gated off
        assert infer_mod.dkt_is_active() is False

    def test_low_auc_never_active(self, seeded_db, tmp_path, monkeypatch):
        ckpt = tmp_path / "dkt.pt"
        _write_checkpoint(ckpt, pretrained=True, val_auc=0.3)
        monkeypatch.setattr(infer_mod, "_BEST_CHECKPOINT", ckpt)
        monkeypatch.setattr("engine.config.DKT_MIN_AUC", 0.7)
        assert infer_mod.dkt_is_active() is False

    def test_meta_exposes_pretrained_flag(self, tmp_path, monkeypatch):
        ckpt = tmp_path / "dkt.pt"
        _write_checkpoint(ckpt, pretrained=True, val_auc=0.8)
        monkeypatch.setattr(infer_mod, "_BEST_CHECKPOINT", ckpt)
        assert infer_mod.checkpoint_meta()["pretrained"] is True


class TestPretrainRun:
    def test_pretrain_writes_pretrained_checkpoint(self, seeded_db, tmp_path, monkeypatch):
        from engine.tracing import pretrain as pretrain_mod

        ckpt = tmp_path / "dkt_pretrained.pt"
        monkeypatch.setattr(pretrain_mod, "_BEST_CHECKPOINT", ckpt)

        result = pretrain_mod.pretrain(
            n_sessions=12, steps_per_session=20, n_epochs=2, hidden=16, seed=0
        )
        assert ckpt.exists()
        assert result["checkpoint_path"] == str(ckpt)

        saved = torch.load(ckpt, map_location="cpu", weights_only=True)
        assert saved["pretrained"] is True
        assert saved["n_features"] == N_DKT_FEATURES
        assert saved["n_concepts"] == M

    def test_pretrained_model_predicts(self, seeded_db, tmp_path, monkeypatch):
        from engine.tracing import pretrain as pretrain_mod

        ckpt = tmp_path / "dkt_pretrained.pt"
        monkeypatch.setattr(pretrain_mod, "_BEST_CHECKPOINT", ckpt)
        monkeypatch.setattr(infer_mod, "_BEST_CHECKPOINT", ckpt)
        pretrain_mod.pretrain(
            n_sessions=12, steps_per_session=20, n_epochs=2, hidden=16, seed=0
        )

        history = [(cid, True, float(i)) for i, cid in enumerate(list(load_index())[:4])]
        preds = infer_mod.predict(history)
        assert preds is not None
        assert len(preds) == M
