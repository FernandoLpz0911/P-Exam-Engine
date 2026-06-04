# Scheduler — FSRS

FSRS (Free Spaced Repetition Scheduler) is the modern successor to SM-2 (the classic
Anki algorithm). It models memory with three quantities and schedules each concept's
next review for the moment retention is predicted to drop to a target (default 90%).

This is the **reliable, day-one** half of the learning engine. It needs no training data
and works from the first interaction. DKT layers on top once data accumulates.

## 1. The three state variables

| Symbol | Name | Meaning |
|---|---|---|
| **S** | Stability | days for retrievability to fall from 100% → 90% |
| **D** | Difficulty | intrinsic hardness of the concept, 1 (easy) … 10 (hard) |
| **R** | Retrievability | current predicted probability of recall, given elapsed time |

**Retrievability** as a function of elapsed days `t` and current stability `S`:

```
R(t, S) = (1 + FACTOR · t / S) ^ DECAY
```

with FSRS-4.5 power-forgetting constants (`DECAY ≈ -0.5`, `FACTOR = 19/81`). Pull the
exact constants and D/S update equations from the current FSRS reference:

- Algorithm spec: the open `open-spaced-repetition/fsrs4anki` wiki
- Reference implementation: **`py-fsrs`** (PyPI / GitHub)

> **Recommended:** depend on `py-fsrs` for the update equations and the default
> parameter set, and write a thin wrapper that persists `card_state` to SQLite. Also
> implement the update yourself in NumPy in `scheduler/fsrs_core.py` and unit-test it
> against `py-fsrs` outputs. You get correctness *and* demonstrable understanding.

## 2. Update cycle (every answered problem)

```
inputs:  current (S, D), elapsed days since last_review, grade ∈ {1,2,3,4}
         (Again / Hard / Good / Easy — see DATA_MODELS.md §2)

1. R    = retrievability(elapsed, S)
2. D'   = clamp(update_difficulty(D, grade), 1, 10)
3. S'   = update_stability(S, D, R, grade)
4. due  = last_review + interval_for_target(S', target_retention=0.90)
5. persist (S', D', due, reps+1, lapses+[grade==1], state transition)
```

- **New card** (never seen): initialize S, D from the FSRS "first rating" rules per grade.
- **Lapse** (grade = Again): enter `relearning`, stability drops sharply, short interval.
- **Target retention** is a knob: lower it (e.g. 0.85) to cover more ground; raise it
  near the exam to firm things up.

## 3. Choosing the interval

Given desired retention `r*` and new stability `S'`, invert the forgetting curve:

```
interval_days = S' · (r*^(1/DECAY) − 1) / FACTOR
```

Round to a sensible granularity. Cap the maximum interval so nothing disappears for
months before the exam.

## 4. How FSRS feeds `/next`

`/next` blends three things:

1. **Due cards** — `card_state.due <= now`, ranked by how overdue × `exam_weight`.
2. **Frontier concepts** — not yet `mastered`, but all prerequisites mastered
   (graph walk; see `CONCEPT_GRAPH.md` §5). Introduced even if no card is due.
3. **Interleaving** — within a session, avoid serving the same category back-to-back.

**Mastery gate** (initial heuristic): a concept is `mastered` when
`stability ≥ MASTERY_STABILITY_DAYS` (e.g. 21) **and** `reps ≥ 3` with the last rep
correct. Tune later, optionally replace with a DKT threshold.

## 5. Module layout

```
engine/scheduler/
├── fsrs_core.py      — pure functions: retrievability, update_difficulty,
│                       update_stability, interval_for_target  (UNIT TESTED)
├── policy.py         — /next ranking: due ∪ frontier, weight × weakness, interleave
├── mastery.py        — mastery gate + prerequisite unlocking (graph walk)
└── store.py          — read/write card_state in SQLite
```

## 6. Tests that must exist before wiring to the API

- `R(0, S) == 1.0` and `R(S, S) ≈ 0.90` (definition of stability).
- Stability is non-decreasing on a correct review, decreases on a lapse.
- Difficulty stays within [1, 10] under repeated extreme grades.
- A concept with unmet prerequisites is never returned by `policy.next()`.
- `fsrs_core` outputs match `py-fsrs` within tolerance on a battery of random inputs
  (use `hypothesis` for property-based coverage).

A miscalibrated scheduler silently wastes study time — these tests are not optional.
