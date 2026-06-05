# Roadmap

Build in order. **Each phase must run end to end before the next begins.** Every phase
produces something usable on its own. Check items off as you go (Claude Code can edit this
file). Reference the phase/task id in commit messages (e.g. `P2.3 implement FSRS update`).

Legend: `[ ]` todo · `[~]` in progress · `[x]` done

## Phase 0 — Environment & skeleton

Goal: tools verified, repo scaffolded, three smoke tests pass.

- [x] **P0.1** Install Python 3.11+, create `.venv`, `pip install -r requirements.txt`.
- [x] **P0.2** Install PyTorch CUDA build; verify `torch.cuda.is_available()` is `True`
      and device is the GTX 1660 Super.
- [x] **P0.3** Confirm SciPy is working: `from scipy.stats import binom, norm` and a
      sample `binom.pmf` / `norm.cdf` compute.
- [x] **P0.4** Scaffold `engine/` package per `CLAUDE.md` §4 with empty modules + `main.py`.
- [x] **P0.5** FastAPI `GET /health` returns `{cuda, db}` status booleans.
- [x] **P0.6** Set up `pytest` + `ruff`; CI-style `make test` / `make lint` shortcuts.

**Exit:** `/health` shows all green; `pytest` runs (even with zero tests). ✓

## Phase 1 — Concept graph & data layer

Goal: the seed graph lives in SQLite and is queryable.

- [x] **P1.1** Create SQLite schema from `docs/DATA_MODELS.md` §1 (`engine/db/schema.sql`).
- [x] **P1.2** `engine/db/seed.py`: load `data/concept_graph.seed.json` → `concept` +
      `concept_prereq`. Reject cycles / dangling prereqs on load.
- [x] **P1.3** Data-access layer (`engine/db/dao.py`): get concept, prereqs, all nodes/edges.
- [x] **P1.4** `GET /concepts` returns nodes + edges (for the dashboard graph view).
- [x] **P1.5** Assign + persist the stable `concept_index` map (`tracing/concept_index.json`).

**Exit:** `GET /concepts` returns all 44 nodes with prerequisites. ✓

## Phase 2 — FSRS scheduler (the core loop)

Goal: a working spaced-repetition study loop with **no ML and no LLM yet**.

- [x] **P2.1** `scheduler/fsrs_core.py` pure functions (retrievability, D/S updates,
      interval). Depend on `py-fsrs` *and* implement in NumPy; cross-test them.
- [x] **P2.2** Unit + property tests from `docs/SCHEDULER_FSRS.md` §6 (do this with P2.1).
- [x] **P2.3** `scheduler/store.py` read/write `card_state`; initialize new cards.
- [x] **P2.4** `scheduler/mastery.py` prerequisite unlocking + mastery gate (graph walk).
- [x] **P2.5** `scheduler/policy.py` `/next` ranking: due ∪ frontier, `weakness × weight`,
      interleave categories.
- [x] **P2.6** `POST /answer` (placeholder problems ok): grade flag in → grade mapping →
      FSRS update → persist → return `next_review_at`.
- [x] **P2.7** `session` create/close; log every interaction row.

**Exit:** you can loop `/next` → `/answer` repeatedly and watch due dates + card states
evolve sensibly. ✓

## Phase 3 — Algorithmic problem generator

Goal: infinite real Exam P problems with guaranteed-correct answers.

- [x] **P3.1** `generation/base.py`: `Problem` dataclass + `generate()` dispatcher +
      distractor helpers.
- [x] **P3.2** `generation/discrete.py` (binomial, poisson, geometric, negbinom,
      hypergeom, discrete uniform, bernoulli).
- [x] **P3.3** `generation/continuous.py` (normal, exponential, gamma, continuous uniform,
      beta, lognormal, chi-square, moments, pareto, weibull).
- [x] **P3.4** `generation/probability.py` (set/axioms/conditional/independence/bayes/
      counting).
- [x] **P3.5** `generation/multivariate.py` (joint, marginal, conditional, covariance,
      correlation, conditional/total expectation, sums, order statistics, CLT, chebyshev,
      transformations_multi).
- [x] **P3.6** Distractor recipes keyed to misconceptions (`PROBLEM_GENERATION.md` §3).
- [x] **P3.7** Answer-key unit tests for **every** generator (non-negotiable) + hypothesis
      invariants.
- [x] **P3.8** Wire `/next` to emit a real generated problem; `/answer` grades against the
      computed answer (MC exact, free-response within tolerance) and logs seed+params.

**Exit:** `/next` serves a real, varied Exam P problem each call; grading is correct;
problems are reproducible from `(kind, ask, params, seed)`. ✓

## Phase 4 — Deterministic feedback (no LLM)

Goal: instant, always-correct feedback — a worked solution plus a diagnosis of the
student's specific error. Zero external dependencies.

- [x] **P4.1** `feedback/solve.py`: one `solve_<kind>_<ask>()` per generator variant,
      returning `Solved(answer, steps, intermediates)`. Reuse the generator's computation;
      do not recompute the answer independently.
- [x] **P4.2** `feedback/render.py`: `Solved` → client payload (LaTeX/text steps).
- [x] **P4.3** `feedback/misconceptions.py`: distractor tag → note template + generic
      fallback (`FEEDBACK.md` §3). Every distractor tag must have a mapped note.
- [x] **P4.4** `feedback/compose.py`: `(problem, user_answer, distractor_tag)` →
      `{note?, solution_steps}`. Note only when wrong; solution always available.
- [x] **P4.5** **Cross-check test (non-negotiable):** every `solve_*` final-step value
      equals the generator's `correct_answer` for the same `(params, seed)`. This guards
      both generators at once.
- [x] **P4.6** `/answer` returns `{is_correct, correct_answer, note?, solution_steps,
      next_review_at}`. Forced solution on wrong; collapsible on correct.
- [x] **P4.7** Error-correction loop: on a wrong answer, have `scheduler/policy.py`
      surface a fresh problem of the same `(kind, ask)` within the next 1–3 items.

**Exit:** wrong answers instantly produce a correct worked solution + a specific
misconception note; a same-type retry appears shortly after. No model, no latency. ✓

## Phase 5 — DKT knowledge tracing

Goal: a trained LSTM improves next-concept selection and powers readiness.

- [x] **P5.1** `tracing/dataset.py`: SQLite interactions → padded `(concept, correct)`
      sequences, split by session.
- [x] **P5.2** `tracing/model.py` DKT LSTM (`KNOWLEDGE_TRACING_DKT.md` §2).
- [x] **P5.3** `tracing/train.py` loop: BCE+mask, grad clip, AUC eval, checkpoint, logs.
- [x] **P5.4** `tracing/infer.py`: load checkpoint → P(correct) per concept for current
      history.
- [x] **P5.5** `POST /train` triggers retrain; gate activation on `DKT_MIN_INTERACTIONS`
      and a val-AUC floor.
- [x] **P5.6** Hybrid `/next`: when DKT active, use `1 − P(correct)` as the weakness term;
      else FSRS-only.
- [x] **P5.7** Generate synthetic interaction data (simulated student) to validate the
      training pipeline before you have real volume.

**Exit:** `/train` produces a checkpoint with val-AUC > floor; `/next` ranking shifts to
DKT-driven weakness once enough data exists; FSRS-only path still works below the gate. ✓

## Phase 6 — Frontend & dashboard

Goal: a real study UI and a knowledge dashboard.

- [x] **P6.1** Vite + React + TypeScript scaffold in `frontend/`.
- [x] **P6.2** Study view: fetch `/next`, render problem (LaTeX via KaTeX), submit
      `/answer`, show correctness + correct answer instantly, render the worked solution
      and (if wrong) the misconception note.
- [x] **P6.3** Dashboard: per-concept FSRS states, weak-spot sort, DKT gate progress,
      train button.
- [x] **P6.4** Concept-graph view (nodes colored by mastery) from `/concepts` + `/state`
      — rendered as sortable concept table with state tags and stability bars.
- [x] **P6.5** Mock exam mode: 30-question timed session, per-category results, score
      vs. 70% pass threshold. `POST /mock-exam/start` + `POST /mock-exam/grade`.
- [ ] **P6.6** (optional) Node + TypeScript Express **BFF** in `bff/` — add only if
      multi-user/auth is now in scope.

**Exit:** you can run a full study session in the browser and see your knowledge state
and readiness update. ✓

## Phase 7 — Readiness model & validation (the proof of concept)

Goal: a calibrated readiness score and a logged record that the tool worked.

- [x] **P7.1** `analytics/readiness.py`: combine DKT P(correct) × category bands × tiers
      → 0–1 score.
- [x] **P7.2** Calibrate the pass cutoff against SOA sample-exam scores; persist
      `readiness_snapshot` over time. `POST /sample-exam` tags each exam with the
      current predicted readiness for calibration.
- [x] **P7.3** `analytics/charts.py`: readiness-over-time, per-category mastery,
      predicted-vs-actual scatter (matplotlib PNG endpoints).
- [x] **P7.4** Keep a study journal (auto from interaction log): hours, concepts covered,
      sample-exam scores, predicted vs. actual. `GET /journal` endpoint.
- [ ] **P7.5** Sit Exam P. Record the result. ✓ This closes the proof of concept.
- [x] **P7.6** (stretch) Ablation: FSRS-only vs FSRS+DKT selection on simulated data.
      `POST /ablation` + `POST /ablation/chart` — runs full sim, returns readiness curves.

**Exit:** a documented before/after story and, ideally, a passing P score.

## Phase 8 — Fork the path (later)

Pick one once Phase 7 lands:

- **Commercialize:** multi-user + auth, cloud deploy, add Exam FM, polish UX.
- **Research:** formalize the ablation, write up the hybrid FSRS+DKT method and the
  fully-deterministic feedback design, submit to EDM/L@S or the Sanchez lab.

Don't decide now. Build through Phase 7 first; the data will tell you which fork is real.
