# Architecture

## 1. Design principles

1. **The math is deterministic; so is the feedback.** Correctness of answers is owned by
   Python (closed-form / `scipy.stats`), and explanations come from a worked-solution
   generator that shares that same computation. There is no LLM in the core — nothing can
   improvise a wrong number or a wrong explanation.

2. **Two complementary learning signals.**
   - **FSRS** (rule-based) answers *"when should this be reviewed?"* and works from the
     very first interaction (no cold-start problem).
   - **DKT** (learned) answers *"what is the student actually weak on, and will they get
     the next problem right?"* It needs data, so it activates later and *augments* FSRS.

3. **Local-first, escalate later.** Everything runs on one machine. The Node/TypeScript
   BFF and any cloud concerns are deferred until commercialization.

4. **Everything is logged.** The proof of concept is an empirical claim ("this made me
   pass faster"). That requires a complete, replayable interaction log.

## 2. Component map

```
┌──────────────────────────────────────────────────────────────────┐
│  FRONTEND  │ TypeScript + React (Vite)                            │
│  • Study session view (problem, answer entry, feedback)           │
│  • Dashboard (retention curves, weak-spot heatmap, readiness)     │
└───────────────────────────┬──────────────────────────────────────┘
                            │ REST / JSON
┌───────────────────────────┼──────────────────────────────────────┐
│  BFF (OPTIONAL, Phase 6)  │ Node.js + TypeScript (Express)        │
│  • User sessions / auth (when multi-user)                         │
│  • Orchestrates persistence, proxies ML calls                     │
│  • For the single-user MVP this layer is SKIPPED.                 │
└───────────────────────────┬──────────────────────────────────────┘
                            │ REST / JSON (internal)
┌───────────────────────────┼──────────────────────────────────────┐
│  ENGINE  │ Python + FastAPI                                        │
│                                                                    │
│  scheduler/   FSRS: card states, due dates, review ordering        │
│  tracing/     DKT: PyTorch LSTM, training, P(correct) inference    │
│  generation/  Algorithmic problem gen + closed-form answer keys    │
│  feedback/    Worked-solution generator + misconception notes      │
│  analytics/   Readiness score, retention curves (matplotlib)       │
│  db/          SQLite schema + typed data access                    │
│  main.py      Endpoints (see §4)                                   │
└───────────────────────────────────┬──────────────────────────────┘
                                    │
                            ┌───────┴────────┐
                            │ SQLite (app.db) │
                            │ graph, logs,    │
                            │ card states     │
                            └────────────────┘
```

### Why a separate Python engine and an optional Node BFF?

The ML must be Python (PyTorch, SciPy). Two honest options:

- **MVP (recommended to start):** React frontend → FastAPI directly. One backend.
  Simplest path to a working tool.
- **Toward product (Phase 6):** introduce a thin Node/TypeScript Express BFF that owns
  user accounts, sessions, and persistence orchestration, and proxies ML requests to the
  Python engine. This is the legitimate place TypeScript/Node earn their spot on the résumé.

Do **not** build an artificial Node backend during the MVP just to use Node.

## 3. The core study loop (sequence)

```
1. Client requests the next item:           GET /next
2. Engine picks a concept:
      • candidates = FSRS-due cards ∪ unlocked-by-prereqs concepts
      • if DKT is trained: rank by lowest predicted P(correct) × exam weight
      • else: rank by FSRS urgency × exam weight
3. Engine generates a problem for that concept:
      generation/ produces (statement, params, correct_answer, distractors, seed)
4. Client shows the problem; user answers:   POST /answer {item_id, response}
5. Engine grades deterministically (compare to closed-form answer)
6. Engine updates state:
      • FSRS: update (Difficulty, Stability) from the grade → new due date
      • DB: append an interaction row (for DKT training + analytics)
7. Engine builds feedback deterministically:
      feedback/ → misconception note (from the chosen distractor's tag, if wrong)
                + worked solution (same computation as the answer, formatted as steps)
8. Response returns: {correct?, correct_answer, note?, solution_steps, next_review_at}
9. Periodically (offline): retrain DKT on accumulated interactions
```

The loop is fully functional after **Phase 2 (FSRS)** even with no feedback text and no
DKT. Each later phase enriches steps 2, 3, and 7.

## 4. API surface (initial)

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | liveness + CUDA/DB status |
| `GET` | `/concepts` | concept graph (nodes + edges) |
| `GET` | `/next` | next concept + freshly generated problem |
| `POST` | `/answer` | submit response → grade, state update, feedback |
| `GET` | `/state` | current knowledge state (per-concept stability/retrievability) |
| `GET` | `/readiness` | calibrated exam-readiness score + breakdown |
| `POST` | `/train` | (dev) trigger a DKT retrain on logged interactions |
| `GET` | `/charts/{kind}` | matplotlib-rendered PNG or JSON for client-side charts |

## 5. Data flow for the two models

**FSRS (online, every answer):**
```
grade (Again/Hard/Good/Easy) + elapsed_time + current card state
        → FSRS update → new (Difficulty, Stability) → new due date
        → persisted immediately
```

**DKT (offline, batched):**
```
all interactions, ordered per session
        → sequences of (concept_id, correct) one-hot vectors
        → LSTM training (PyTorch, GPU) → checkpoint
        → at inference: feed recent history → P(correct) per concept
        → feeds the /next ranking and the /readiness score
```

## 6. Failure & degradation behavior

- **Feedback is always available.** Computed locally, no external dependency.
- **DKT not yet trained:** `/next` and `/readiness` fall back to FSRS-only logic.
- **GPU unavailable:** PyTorch falls back to CPU; DKT is small enough that this is fine.

## 7. Where each skill lives

| Skill | Module | Concrete use |
|---|---|---|
| **PyTorch** | `tracing/` | DKT LSTM: train + infer P(correct) |
| **NumPy** | `scheduler/`, `generation/` | FSRS math, parameter sampling |
| **pandas** | `analytics/`, `tracing/` | interaction logs → training frames, stats |
| **matplotlib** | `analytics/` | retention curves, weak-spot heatmap, readiness gauge |
| **SciPy** | `generation/`, `feedback/` | closed-form answers + worked-solution values |
| **TypeScript** | `frontend/`, `bff/` | study UI, dashboard, BFF |
| **Node.js** | `bff/` | Express BFF (Phase 6) |
