# Adaptive Exam-Prep Engine

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.5.1-EE4C2C?logo=pytorch&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18.3-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.5-3178C6?logo=typescript&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

A local-first adaptive tutoring system that compresses time-to-mastery for standardized
exams. Combines FSRS-5 spaced-repetition scheduling, Deep Knowledge Tracing (PyTorch
LSTM), an algorithmic problem generator, and deterministic feedback — with no LLM in
the core loop.

**Validation target:** SOA **Exam P** (Probability). The author is using this as their
primary study tool to pass Exam P; that pass/fail outcome is the proof of concept.

---

## How it works

The system models a **44-node concept graph** covering the full Exam P probability
syllabus, with prerequisite edges, exam-weight tiers, and an algorithmic problem
generator per concept. Every study session runs this loop:

1. **Schedule** — FSRS memory-decay curves pick the concept with the highest-yield
   review need (weakness × exam weight × prerequisite warmth)
2. **Generate** — a novel, uniquely-seeded problem is produced with a provably-correct
   closed-form answer via SciPy
3. **Grade** — your answer is checked deterministically against the computed answer
4. **Explain** — a worked solution and misconception note are emitted from the same
   math that produced the answer — no model, no hallucination risk
5. **Update** — the FSRS card state updates; after 300 answered questions, a DKT LSTM
   augments the next-concept policy with cross-concept transfer estimates

**Cold-start mechanism:** first encounter with any concept presents a practice problem
before theory, leveraging the generation effect. Theory and worked solution follow
immediately after the attempt.

**Difficulty ladder:** per-concept questions are gated by tier — tier-1 problems unlock
at 0 reps, tier-2 at 3 reps, tier-3 at 6 reps — preventing exposure to multi-step
problems before fundamentals are stable.

---

## Tech Stack

| Layer | Technology | Role |
|---|---|---|
| ML engine | Python 3.12 + FastAPI | FSRS, DKT, problem generation, feedback, analytics |
| Scheduling | py-fsrs (FSRS-5) | Memory-decay scheduling, early-reinforcement cap |
| Knowledge tracing | PyTorch 2.5.1 LSTM | Cross-concept transfer (activates at 300 interactions) |
| Math | NumPy, SciPy, pandas | Closed-form problem generation and answer computation |
| Charts | matplotlib | Readiness timeline, per-category mastery, predicted vs. actual |
| Storage | SQLite + sqlmodel | Concept graph, interaction log, card states, sessions |
| Frontend | React 18.3 + TypeScript 5.5 | Study UI, knowledge dashboard, mock exam |
| Build tool | Vite 5.4 | Frontend dev server with `/api` proxy to FastAPI |
| Math rendering | KaTeX 0.16 | In-browser LaTeX rendering for problems and solutions |
| Linting | ruff | Python linting and import sorting |
| Testing | pytest + hypothesis | Unit tests + property-based tests for math functions |

---

## Installation

**Prerequisites:** Python 3.12+, Node 18+, `make`

### 1. Clone and enter the project

```bash
git clone <repo-url>
cd LearningModel
```

### 2. Create a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install PyTorch (CUDA 12.1 build for GTX 1660 Super)

```bash
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

> CPU-only alternative: `pip install torch` (no `--index-url`). DKT trains in seconds even on CPU.

### 4. Install all remaining Python dependencies

```bash
pip install -r requirements.txt
```

### 5. Install frontend dependencies

```bash
cd frontend && npm install && cd ..
```

### 6. Seed the database

```bash
make seed
```

This runs `scripts/write_theory.py` (writes pedagogical theory for all 44 concepts to
`data/concept_theory.json`) then `engine.db.seed` (creates `data/app.db` and loads the
concept graph).

### 7. Verify the environment

```bash
# CUDA check
python -c "import torch; print('CUDA:', torch.cuda.is_available())"

# SciPy sanity check
python -c "from scipy.stats import norm; print('norm.cdf(0):', norm.cdf(0.0))"

# API health check (start the engine first)
make run   # in a separate terminal
curl http://localhost:8000/health
# → {"cuda": true, "db": true}
```

---

## Usage and Quick Start

### Start the full stack

```bash
# Terminal 1 — FastAPI engine on http://localhost:8000
make run

# Terminal 2 — Vite dev server on http://localhost:5173
cd frontend && npm run dev
```

Open `http://localhost:5173` in a browser and begin studying.

### Programmatic API example

The following Python script demonstrates the core study-loop endpoint sequence using
the standard library `urllib`:

```python
import json
import urllib.request

BASE = "http://localhost:8000"

def post(path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body else b""
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())

def get(path: str) -> dict:
    with urllib.request.urlopen(f"{BASE}{path}") as resp:
        return json.loads(resp.read())

# 1. Open a study session
session = post("/session")
session_id = session["session_id"]
print(f"Session {session_id} started at {session['started_at']}")

# 2. Fetch the next problem
item = get(f"/next?session_id={session_id}")
print(f"\nConcept: {item['concept_name']}")
print(f"Problem: {item['statement']}")
for i, choice in enumerate(item['choices']):
    print(f"  {chr(65+i)}) {choice}")

# 3. Submit an answer (A/B/C/D)
result = post("/answer", {
    "item_id": item["item_id"],
    "user_answer": "A",
    "elapsed_ms": 45000,   # time spent on the problem in milliseconds
})
print(f"\nCorrect: {result['is_correct']}")
print(f"Right answer: {result['correct_answer']}")
print(f"Next review: {result['next_review_at']}")
print("\nWorked solution:")
for step in result["solution_steps"]:
    print(f"  {step}")
if result["note"]:
    print(f"\nMisconception note: {result['note']}")

# 4. Close the session
closed = post(f"/session/{session_id}/close")
print(f"\nSession closed at {closed['ended_at']}")
```

### Other useful endpoints

```bash
# Knowledge state for all 44 concepts
curl http://localhost:8000/state

# Readiness score + per-category breakdown
curl http://localhost:8000/readiness

# DKT status and gate progress
curl http://localhost:8000/dkt/status

# Concept-level speed analytics (avg solve time vs. 6-min exam target)
curl http://localhost:8000/analytics/timing

# Trigger a DKT training run (requires ≥300 answered interactions)
curl -X POST http://localhost:8000/train

# Log a practice exam score (0.0–1.0)
curl -X POST http://localhost:8000/sample-exam \
     -H "Content-Type: application/json" \
     -d '{"score": 0.72, "notes": "ACTEX practice set 1"}'
```

---

## Project Structure

```
.
├── Makefile                          — install / test / lint / run / dev / seed / reset-db
├── requirements.txt                  — Python dependencies
├── pyproject.toml                    — ruff + pytest configuration
│
├── data/
│   ├── concept_graph.seed.json       — 44-node Exam P concept graph (source of truth)
│   ├── concept_theory.json           — pedagogical theory per concept (generated by seed)
│   └── app.db                        — SQLite database (generated, gitignored)
│
├── engine/                           — Python FastAPI ML service
│   ├── main.py                       — API entrypoint, all route handlers
│   ├── config.py                     — FSRS params, DKT thresholds, difficulty tiers
│   ├── scheduler/
│   │   ├── store.py                  — FSRS card state CRUD + apply_rating()
│   │   ├── policy.py                 — next-concept selection (FSRS + DKT hybrid)
│   │   ├── fsrs_core.py              — FSRS-5 algorithm wrapper (py-fsrs)
│   │   ├── mastery.py                — per-concept mastery estimates
│   │   └── retry.py                  — relearning / lapse handling
│   ├── generation/
│   │   ├── base.py                   — generator protocol, pick_ask(), seeded dispatch
│   │   ├── difficulty.py             — (kind, ask) → tier 1/2/3 mapping
│   │   ├── probability.py            — set theory, Bayes, conditional probability
│   │   ├── discrete.py               — binomial, Poisson, geometric, hypergeometric, NB
│   │   ├── continuous.py             — uniform, exponential, normal, gamma, beta, Pareto
│   │   └── multivariate.py           — joint, marginal, covariance, order statistics
│   ├── feedback/
│   │   ├── solve.py                  — deterministic worked-solution generator
│   │   ├── misconceptions.py         — distractor → misconception note mapping
│   │   ├── compose.py                — assembles final feedback payload
│   │   └── render.py                 — KaTeX-safe markdown formatting
│   ├── tracing/
│   │   ├── model.py                  — DKT LSTM (PyTorch)
│   │   ├── train.py                  — training loop, early stopping, val-AUC
│   │   ├── infer.py                  — per-concept p(correct) inference
│   │   ├── dataset.py                — interaction sequence dataset
│   │   ├── synthetic.py              — synthetic warm-up data for cold start
│   │   └── concept_index.py          — concept-id ↔ integer index mapping
│   ├── analytics/
│   │   ├── readiness.py              — composite readiness score (FSRS + DKT blend)
│   │   ├── charts.py                 — matplotlib: timeline, category, predicted-vs-actual
│   │   └── ablation.py               — FSRS-only vs. hybrid AUC comparison
│   └── db/
│       ├── schema.sql                — SQLite schema (concepts, interactions, card_state …)
│       ├── dao.py                    — data access objects
│       ├── connection.py             — connection pool + context manager
│       └── seed.py                   — loads concept_graph.seed.json + theory into app.db
│
├── frontend/                         — React 18 + TypeScript + Vite
│   ├── src/
│   │   ├── App.tsx                   — tab router (Study / Dashboard / Mock Exam)
│   │   ├── api.ts                    — typed HTTP client for FastAPI (proxied via /api)
│   │   ├── types.ts                  — shared TypeScript interfaces
│   │   └── components/
│   │       ├── StudySession.tsx      — study loop UI (cold attempt, theory, Q&A, timer)
│   │       ├── Dashboard.tsx         — readiness gauge, DKT status, speed analytics
│   │       └── MockExam.tsx          — timed 30-question mock exam with score breakdown
│   └── vite.config.ts                — `/api` → `http://localhost:8000` proxy
│
├── scripts/
│   └── write_theory.py               — generates data/concept_theory.json for all 44 concepts
│
├── tests/
│   ├── test_phase1.py                — concept graph + data layer
│   ├── test_phase2.py                — FSRS scheduler (unit + property-based)
│   ├── test_phase3.py                — problem generator (closed-form answer correctness)
│   ├── test_phase4.py                — feedback (worked solution, misconception mapping)
│   ├── test_phase5.py                — DKT training + inference
│   ├── test_phase7.py                — readiness model + analytics
│   ├── test_ablation.py              — FSRS-only vs. hybrid policy comparison
│   └── test_smoke.py                 — end-to-end API smoke tests
│
└── docs/                             — full specification documents
    ├── ARCHITECTURE.md
    ├── CONCEPT_GRAPH.md
    ├── DATA_MODELS.md
    ├── SCHEDULER_FSRS.md
    ├── KNOWLEDGE_TRACING_DKT.md
    ├── PROBLEM_GENERATION.md
    ├── FEEDBACK.md
    ├── ROADMAP.md
    └── RESUME_NOTES.md
```

---

## Make targets

| Target | Action |
|---|---|
| `make install` | Create `.venv`, install PyTorch (CUDA 12.1), install `requirements.txt` |
| `make seed` | Generate `concept_theory.json`, create and populate `data/app.db` |
| `make run` | Start FastAPI on `http://localhost:8000` with hot-reload |
| `make dev` | Start FastAPI + Vite dev server concurrently |
| `make test` | Run `pytest tests/ -v` |
| `make lint` | Run `ruff check engine/ tests/` |
| `make reset-db` | Delete `data/app.db` and re-seed from scratch |

---

## Contributing

This is a personal research project, but patches are welcome.

1. **Fork** the repository and create a branch off `main`:
   ```bash
   git checkout -b feature/your-change
   ```

2. **Run tests and lint** before committing — both must pass:
   ```bash
   make test
   make lint
   ```

3. **One concern per commit.** Reference the relevant phase and task from
   [docs/ROADMAP.md](docs/ROADMAP.md) in the commit message, e.g.:
   ```
   P3.4 add hypergeometric mean/variance ask
   ```

4. **Do not modify FSRS parameters or DKT hyperparameters inline.** All tunable
   values live in `engine/config.py` and can be overridden with environment variables.

5. **Math must be testable.** Any new problem generator or answer formula needs a
   unit test in `tests/test_phase3.py` before it is wired into the API.

6. **No LLM in the core.** Generative or retrieval features are deferred to Phase 7
   and must be flagged as optional add-ons. See [docs/FEEDBACK.md](docs/FEEDBACK.md) §6.

7. Submit a pull request with a clear description of what changed and why.
