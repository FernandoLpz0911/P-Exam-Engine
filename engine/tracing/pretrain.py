"""Pretrain DKT on synthetic data so its predictions are useful from day one.

A single learner cannot produce the hundreds of interactions DKT needs before it
beats FSRS — exactly during the early window that matters most. Pretraining fits
the model to a plausible synthetic learning curve and writes the weights to the
live checkpoint flagged ``pretrained``. ``infer.dkt_is_active`` lets a pretrained
checkpoint bypass the real-interaction-count gate; once enough real interactions
exist, online ``train`` overwrites it with a data-fitted model.

Run directly to (re)generate the checkpoint:  ``python -m engine.tracing.pretrain``
"""
from __future__ import annotations

import torch

from engine.tracing.concept_index import load as load_index
from engine.tracing.features import N_DKT_FEATURES
from engine.tracing.train import _BEST_CHECKPOINT


def pretrain(
    n_sessions: int = 40,
    steps_per_session: int = 30,
    n_epochs: int = 30,
    hidden: int = 64,
    seed: int = 0,
) -> dict:
    """Train DKT on synthetic data and save it as the live pretrained checkpoint.

    Returns {val_auc, n_interactions, checkpoint_path}. The synthetic training
    runs in a throwaway DB, so the real app.db is untouched.
    """
    from engine.analytics.ablation import warmup_and_train

    concept_index = load_index()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    _concepts, model, n_warmup, val_auc = warmup_and_train(
        concept_index,
        n_warmup_sessions=n_sessions,
        n_warmup_steps=steps_per_session,
        n_epochs=n_epochs,
        hidden=hidden,
        seed=seed,
        device=device,
    )
    if model is None:
        return {"val_auc": None, "n_interactions": n_warmup, "checkpoint_path": None}

    _BEST_CHECKPOINT.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "epoch": -1,
            "val_auc": val_auc,
            "n_concepts": len(concept_index),
            "hidden": model.lstm.hidden_size,
            "layers": model.lstm.num_layers,
            "dropout": 0.2,
            "n_features": N_DKT_FEATURES,
            "pretrained": True,
            "model_state": model.state_dict(),
        },
        _BEST_CHECKPOINT,
    )
    return {
        "val_auc": val_auc,
        "n_interactions": n_warmup,
        "checkpoint_path": str(_BEST_CHECKPOINT),
    }


if __name__ == "__main__":
    print(pretrain())
