"""P7.6 — Ablation: FSRS-only vs FSRS+DKT next-concept selection.

Generates a self-contained simulation:
1. Synthetic warmup interactions → temp DB → train DKT → load weights.
2. Two independent simulated students, same skill model, different policies:
   - FSRS-only: select by exam_weight_tier / (reps + 1)  (urgency proxy)
   - DKT-hybrid: select by (1 − P_dkt) × exam_weight_tier
3. Track readiness over steps for both; return data for plotting.

Everything runs in isolated temp paths — no DB or checkpoint pollution.
"""
from __future__ import annotations

import os
import random
import tempfile
from pathlib import Path

import torch

from engine.analytics.readiness import compute_readiness
from engine.db.dao import Concept
from engine.tracing.dataset import Step, encode_history
from engine.tracing.synthetic import STEP_DAYS


def _fresh_skill(concept_ids: list[str], base: float) -> dict[str, float]:
    return {cid: base for cid in concept_ids}


def _fsrs_score(concept: Concept, reps: dict[str, int]) -> float:
    """Urgency proxy: high-tier and low-rep concepts score highest."""
    return concept.exam_weight_tier / (reps[concept.id] + 1)


def _dkt_score(
    concept: Concept,
    p_correct: dict[str, float],
    reps: dict[str, int],
) -> float:
    """DKT weakness weighted by tier; fall back to urgency proxy if no pred."""
    p = p_correct.get(concept.id, 0.5)
    return (1.0 - p) * concept.exam_weight_tier


def _dkt_predict_batch(
    model: torch.nn.Module,
    history: list[Step],  # (concept_idx, is_correct, time_days)
    n_concepts: int,
    device: torch.device,
) -> dict[int, float]:
    """Run one forward pass on history; return {concept_idx: P(correct)}."""
    x = encode_history(history, n_concepts).unsqueeze(0)
    with torch.no_grad():
        preds = model(x.to(device))   # (1, T, M)
    last = preds[0, -1, :].cpu()
    return {i: float(last[i]) for i in range(n_concepts)}


def _simulate(
    policy: str,                      # "fsrs" | "dkt"
    concepts: list[Concept],
    model: torch.nn.Module | None,    # DKT model (loaded weights); None → FSRS-only
    concept_index: dict[str, int],
    n_steps: int,
    rng: random.Random,
    base_accuracy: float = 0.40,
    improvement_rate: float = 0.015,
    device: torch.device | None = None,
) -> list[dict]:
    """Run one simulation; return [{step, readiness, concept_id}]."""
    if device is None:
        device = torch.device("cpu")

    idx_to_cid = {v: k for k, v in concept_index.items()}
    M = len(concept_index)
    concept_ids = [c.id for c in concepts]

    skill = _fresh_skill(concept_ids, base_accuracy)
    reps: dict[str, int] = {cid: 0 for cid in concept_ids}
    history_idx: list[Step] = []   # (concept_idx, is_correct, time_days)
    log: list[dict] = []

    p_correct_cache: dict[str, float] = {}   # recomputed every step for DKT

    for step in range(n_steps):
        if policy == "fsrs" or model is None:
            concept = max(concepts, key=lambda c: _fsrs_score(c, reps))
        else:
            concept = max(concepts, key=lambda c: _dkt_score(c, p_correct_cache, reps))

        cid = concept.id
        c_idx = concept_index.get(cid, 0)

        p = min(0.95, skill[cid])
        is_correct = int(rng.random() < p)

        history_idx.append((c_idx, is_correct, step * STEP_DAYS))
        reps[cid] += 1
        skill[cid] = min(0.95, skill[cid] + improvement_rate)

        # Refresh DKT predictions only every 5 steps: forward passes dominate runtime.
        if policy == "dkt" and model is not None and (step % 5 == 0 or step == 0):
            idx_preds = _dkt_predict_batch(model, history_idx[-200:], M, device)
            p_correct_cache = {idx_to_cid[i]: v for i, v in idx_preds.items()}

        # Current skill doubles as the P(correct) oracle for the readiness metric.
        readiness, _ = compute_readiness(concepts, skill)
        log.append({"step": step + 1, "readiness": readiness, "concept_id": cid})

    return log


def warmup_and_train(
    concept_index: dict[str, int],
    n_warmup_sessions: int,
    n_warmup_steps: int,
    n_epochs: int,
    hidden: int,
    seed: int,
    device: torch.device,
) -> tuple[list[Concept], torch.nn.Module | None, int, float]:
    """Seed synthetic interactions, train DKT, and load the best checkpoint.

    DB and checkpoint state live entirely under a TemporaryDirectory, so the real
    app.db and checkpoints stay untouched. Returns the concepts loaded from the
    temp DB, the trained model (None if no checkpoint), the interaction count, and
    the validation AUC.
    """
    import engine.tracing.train as train_mod
    from engine.db.connection import init_db
    from engine.db.dao import get_all_concepts
    from engine.db.seed import load as seed_load
    from engine.tracing.synthetic import seed_synthetic
    from engine.tracing.train import train as dkt_train

    with tempfile.TemporaryDirectory() as tmp:
        ckpt_dir = Path(tmp) / "checkpoints"
        ckpt_dir.mkdir()

        previous_db = os.environ.get("DB_PATH")
        os.environ["DB_PATH"] = str(Path(tmp) / "warmup.db")
        try:
            init_db()
            seed_load(Path("data/concept_graph.seed.json"))
            concepts = get_all_concepts()
            n_warmup = seed_synthetic(
                n_sessions=n_warmup_sessions,
                steps_per_session=n_warmup_steps,
                rng_seed=seed,
            )

            previous_paths = (
                train_mod.CHECKPOINT_DIR,
                train_mod._BEST_CHECKPOINT,
                train_mod._TRAIN_LOG,
            )
            train_mod.CHECKPOINT_DIR = ckpt_dir
            train_mod._BEST_CHECKPOINT = ckpt_dir / "dkt_best.pt"
            train_mod._TRAIN_LOG = ckpt_dir / "log.jsonl"
            try:
                result = dkt_train(n_epochs=n_epochs, hidden=hidden, seed=seed)
                trained_auc = result.get("val_auc", float("nan"))
                model = _load_checkpoint(
                    train_mod._BEST_CHECKPOINT, len(concept_index), device
                )
            finally:
                (
                    train_mod.CHECKPOINT_DIR,
                    train_mod._BEST_CHECKPOINT,
                    train_mod._TRAIN_LOG,
                ) = previous_paths
        finally:
            if previous_db is None:
                os.environ.pop("DB_PATH", None)
            else:
                os.environ["DB_PATH"] = previous_db

    return concepts, model, n_warmup, trained_auc


def _load_checkpoint(
    path: Path, n_concepts: int, device: torch.device
) -> torch.nn.Module | None:
    """Load a trained DKT from a checkpoint, or None if the file is absent."""
    from engine.tracing.model import DKT

    if not path.exists():
        return None
    ckpt = torch.load(path, map_location=device, weights_only=True)
    model = DKT(
        n_concepts,
        hidden=ckpt["hidden"],
        layers=ckpt["layers"],
        n_features=ckpt.get("n_features", 0),
    ).to(device)
    model.load_state_dict(ckpt["model_state"])
    model.eval()
    return model


def run_ablation(
    n_warmup_sessions: int = 15,
    n_warmup_steps: int = 25,
    n_trial_steps: int = 300,
    hidden: int = 64,
    n_epochs: int = 30,
    base_accuracy: float = 0.40,
    improvement_rate: float = 0.015,
    seed: int = 42,
) -> dict:
    """Run the full ablation. Returns {fsrs_only, dkt_hybrid, n_warmup_interactions}."""
    from engine.tracing.concept_index import load as load_index

    concept_index = load_index()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    concepts, model, n_warmup, trained_auc = warmup_and_train(
        concept_index, n_warmup_sessions, n_warmup_steps, n_epochs, hidden, seed, device
    )

    # Both policies seed from seed + 1 so they face an identically "lucky" student.
    fsrs_log = _simulate(
        "fsrs", concepts, None, concept_index,
        n_trial_steps, random.Random(seed + 1),
        base_accuracy, improvement_rate, device,
    )
    dkt_log = _simulate(
        "dkt", concepts, model, concept_index,
        n_trial_steps, random.Random(seed + 1),
        base_accuracy, improvement_rate, device,
    )

    return {
        "fsrs_only": fsrs_log,
        "dkt_hybrid": dkt_log,
        "n_warmup_interactions": n_warmup,
        "warmup_val_auc": trained_auc,
    }
