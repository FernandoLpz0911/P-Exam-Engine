# CLAUDE.md — Project Context for Claude Code

> This file is read automatically at the start of every Claude Code session.
> Keep it current. Detailed specs live in `docs/`; this file is the map.

## 1. What this project is

An **adaptive exam-prep engine** that compresses time-to-mastery for standardized
exams using two research-backed mechanisms:

1. **FSRS spaced-repetition scheduling** (rule-based, reliable from day 1)
2. **Deep Knowledge Tracing** (PyTorch LSTM, kicks in once enough data exists)

There is **no LLM in the core.** Problems come from an algorithmic generator with
closed-form answers, and feedback is **deterministic**: a worked-solution generator
(same source of truth as the answer) plus misconception notes keyed to the distractor
the student picked. For a finite computational domain this is more reliable, instant,
and frees the GPU for DKT. Optional generative/retrieval add-ons are deferred to Phase 7
(see `docs/FEEDBACK.md` §6) — only build them if templates prove insufficient.

**First validation target:** SOA **Exam P** (Probability). The author is using this
tool as their primary study driver to pass Exam P — that pass/fail outcome *is* the
proof of concept.

**Trajectory:** local-first → (if it works) commercialize OR write up as research.

## 2. Hard constraints (do not violate without asking)

- **Local-first.** Everything runs on one machine. No mandatory cloud services.
- **No LLM in the core.** Feedback is deterministic (worked-solution generator +
  misconception templates). Do not add a generative model to the core loop. Any LLM or
  embedding-retrieval feature is an *optional Phase-7 add-on* and must be flagged as such.
- **GPU budget: NVIDIA GTX 1660 Super, 6 GB VRAM.** With no LLM, the GPU is dedicated to
  DKT, which is tiny and trains in seconds.
- **Answers and explanations are computed, never improvised.** The worked-solution
  generator shares the generator's computation, so the shown solution and the graded
  answer cannot diverge.
- **Reproducibility.** Seed RNGs. Log every interaction. The validation story depends
  on being able to reconstruct what happened.

## 3. Tech stack

| Layer | Tech | Role |
|---|---|---|
| ML engine | **Python 3.11 + FastAPI** | FSRS, DKT, problem gen, feedback, analytics |
| ML / data | **PyTorch, NumPy, pandas, SciPy, matplotlib** | model + math + charts |
| Feedback | **Deterministic** worked-solution generator + misconception templates | explanations, no LLM |
| App backend (optional) | **Node.js + TypeScript (Express)** | session/persistence BFF, proxies ML service |
| Frontend | **TypeScript + React (Vite)** | study UI + knowledge dashboard |
| Storage | **SQLite** | concept graph, interactions, card states, sessions |

> **MVP simplification:** the frontend may talk to the Python FastAPI engine
> directly. Add the Node/TypeScript BFF in Phase 6 when multi-user/auth matters.

## 4. Repository layout (target)

```
exam-prep-engine/
├── CLAUDE.md                 ← you are here
├── README.md
├── requirements.txt
├── Makefile
├── pyproject.toml
├── data/
│   ├── concept_graph.seed.json   ← Exam P concept graph
│   └── app.db                    ← SQLite (generated, gitignored)
├── docs/                     ← full specs — READ THESE before building a module
├── engine/                   ← Python ML service (FastAPI)
│   ├── main.py               ← API entrypoint
│   ├── scheduler/            ← FSRS implementation
│   ├── tracing/              ← DKT model + training
│   ├── generation/           ← algorithmic problem generator
│   ├── feedback/             ← worked-solution generator + misconception templates
│   ├── analytics/            ← readiness score + charts
│   └── db/                   ← SQLite schema + data access
├── bff/                      ← (Phase 6) Node + TypeScript Express BFF
├── frontend/                 ← (Phase 6) TypeScript + React (Vite)
└── tests/
```

## 5. Build order

0. **Environment & skeleton** — CUDA check, venv, SciPy sanity, FastAPI hello world
1. **Concept graph & data layer** — load seed JSON into SQLite
2. **FSRS scheduler** — the core study loop (works without any ML)
3. **Algorithmic problem generator** — infinite problems, guaranteed-correct answers
4. **Deterministic feedback** — worked-solution generator + misconception notes (no LLM)
5. **DKT knowledge tracing** — PyTorch LSTM, hybrid next-concept policy
6. **Frontend + dashboard** — React study UI, retention/readiness charts
7. **Readiness model & validation** — calibrate to SOA pass threshold; log the journey

Each phase produces something usable. Do not start a phase before the previous one
runs end to end. Full task lists in `docs/ROADMAP.md`.

## 6. Conventions

- **Python:** type hints everywhere, `ruff` for lint, `pytest` for tests. Pure
  functions for the math (FSRS update, answer computation) so they're unit-testable.
- **Determinism:** any function that generates a problem takes an explicit `seed`.
- **No silent magic numbers:** FSRS parameters, DKT hyperparameters, and exam weights
  live in config, not inline.
- **Tests first for math:** the FSRS update and the problem-generator answer keys must
  have unit tests before they're wired into the API.
- **Small commits, one concern each.** Reference the phase/task from `docs/ROADMAP.md`
  (e.g. `P2.3 implement FSRS update`).
- **When unsure about domain content (Exam P math):** ask rather than guess.

## 7. Definition of done for the proof of concept

- The tool can run a full study session: pick concept → serve problem → grade →
  update state → give feedback → schedule next review.
- Knowledge state and a calibrated **readiness score** are visible on a dashboard.
- Every interaction is logged for the validation writeup.
- The author passes Exam P using this as the primary study tool. ✓

## 8. Pointers

- System architecture & data flow → `docs/ARCHITECTURE.md`
- Concept graph schema + Exam P map → `docs/CONCEPT_GRAPH.md`
- Database schema & data models → `docs/DATA_MODELS.md`
- FSRS scheduler spec → `docs/SCHEDULER_FSRS.md`
- DKT model spec → `docs/KNOWLEDGE_TRACING_DKT.md`
- Problem generation (algorithmic) → `docs/PROBLEM_GENERATION.md`
- Deterministic feedback (no LLM) → `docs/FEEDBACK.md`
- Phased task checklists → `docs/ROADMAP.md`
- Resume framing & talking points → `docs/RESUME_NOTES.md`
