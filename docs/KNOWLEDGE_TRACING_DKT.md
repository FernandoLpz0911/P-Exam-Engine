# Knowledge Tracing — DKT

Deep Knowledge Tracing (Piech et al., NeurIPS 2015) is an LSTM that consumes a learner's
sequence of `(concept, correct?)` interactions and predicts the probability they will
answer the *next* item on each concept correctly. It is the **learned** half of the
engine — richer than FSRS's per-card state because it captures cross-concept transfer
(getting better at `uv.exponential` lifts predicted skill on `uv.gamma`).

## 1. Why DKT and FSRS (not either alone)

| | FSRS | DKT |
|---|---|---|
| Works day one | ✓ | ✗ needs data |
| Per-concept memory decay | ✓ explicit | ✗ implicit |
| Cross-concept transfer | ✗ | ✓ |
| Predicts next-item correctness | ✗ via R | ✓ directly |
| Interpretable | ✓ | ✗ |

**Hybrid policy:** FSRS owns *when to review* (scheduling, decay). DKT, once trained,
overrides the *what to study next* ranking with a better weakness estimate and feeds the
readiness score. Before DKT is trained, the system runs FSRS-only — no cold-start gap.

## 2. Model (classic DKT)

- **M** = number of concepts (44 in the seed graph).
- **Input** at step *t*: one-hot encoding of the `(concept_id, correct)` tuple —
  dimension **2M**. (Concept *c* answered correctly → index `c`; incorrectly → index `c + M`.)
- **LSTM**: input 2M → hidden `H` (start with H = 128).
- **Output** at step *t*: linear `H → M` then sigmoid → vector of predicted P(correct)
  for *every* concept.
- **Loss**: binary cross-entropy between the predicted probability for the next
  interaction's concept and its actual 0/1 outcome, masked over the sequence.

```python
import torch
import torch.nn as nn

class DKT(nn.Module):
    def __init__(self, n_concepts: int, hidden: int = 128, layers: int = 1, dropout: float = 0.2):
        super().__init__()
        self.n = n_concepts
        self.lstm = nn.LSTM(
            2 * n_concepts, hidden,
            num_layers=layers,
            batch_first=True,
            dropout=dropout if layers > 1 else 0.0,
        )
        self.out = nn.Linear(hidden, n_concepts)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h, _ = self.lstm(x)               # x: (B, T, 2M) → h: (B, T, H)
        return torch.sigmoid(self.out(h)) # → (B, T, M) = P(correct) per concept
```

The 2M one-hot is memory-cheap for M=44 (88-dim input). On the GTX 1660 Super this
trains in **seconds per epoch**.

## 3. Data pipeline

```
SQLite interaction (ordered by session_id, id)
  → per-session list of (concept_index, is_correct)
  → encode step t as 2M one-hot of (concept, correct)
  → target at t = is_correct of step (t+1), gathered at concept_index of step (t+1)
  → pad/pack variable-length sequences (nn.utils.rnn.pack_padded_sequence)
```

- `concept_index` mapping is fixed and persisted (`tracing/concept_index.json`) so a
  retrained model stays aligned with historical interactions. **Never reindex** without
  retraining from scratch.
- Train/val split **by session**, not by interaction, to avoid leakage within a sequence.

## 4. Training

- Optimizer Adam (lr 1e-2 to 1e-3), gradient clipping (norm 5–10; LSTMs need it).
- Batch by similar sequence length; mask padded steps out of the loss.
- Early-stop on validation AUC. **AUC**, not accuracy — outcomes are imbalanced toward
  correct as the learner improves.
- Checkpoint to `tracing/checkpoints/`. Log train/val loss + AUC per epoch.
- Retrain cadence: cheap enough to run after every session early on; later, nightly or
  every N new interactions. Triggered by `POST /train`.

**Cold-start gate:** DKT needs a few hundred interactions before predictions beat the
FSRS-only baseline. Gate activation on `DKT_MIN_INTERACTIONS` (e.g. 300) and on
validation AUC clearing a floor (e.g. > 0.70).

## 5. Inference & integration

- **Weakness for `/next`:** feed recent interaction history → take the output
  vector's entry per candidate concept → `weakness = 1 − P(correct)`. Rank candidates by
  `weakness × exam_weight`.
- **Readiness score** (`/readiness`): combine DKT P(correct) per concept, weighted by
  SOA category bands and per-concept tiers, into a single 0–1 figure calibrated against
  the exam pass threshold. Persist snapshots (`readiness_snapshot`) to chart the trend.

```
readiness = Σ_category  band_weight(category) ·
              ( Σ_{c in category} tier_weight(c) · P_correct(c) /
                Σ_{c in category} tier_weight(c) )
```

## 6. Module layout

```
engine/tracing/
├── model.py            — DKT nn.Module
├── dataset.py          — SQLite → padded (concept, correct) sequences
├── train.py            — training loop, AUC eval, checkpointing
├── infer.py            — load checkpoint → P(correct) per concept for current history
├── concept_index.json  — stable concept_id → index map (generated once, never reindex)
└── checkpoints/        — *.pt (gitignored)
```

## 7. Stretch goals (only after baseline DKT works and is logged)

- **DKT+** regularization (Yeung & Yeung 2018) — fixes DKT's reconstruction/consistency
  quirks; a clean, citable improvement.
- **SAKT** (self-attentive KT) — transformer alternative. Good for an ablation section.
- **Ablation:** FSRS-only vs FSRS+DKT next-concept selection, measured by practice-exam
  score trajectory. That comparison is the spine of a paper or a strong résumé bullet.
