# Data Models

SQLite is the single store. It holds the concept graph (loaded from the seed JSON), the
per-concept FSRS card state, the complete interaction log (the fuel for DKT and the
validation writeup), and session metadata.

## 1. Schema (DDL)

```sql
CREATE TABLE concept (
    id                TEXT PRIMARY KEY,
    name              TEXT NOT NULL,
    category          TEXT NOT NULL,
    exam_weight_tier  INTEGER NOT NULL,
    summary           TEXT,
    generator_json    TEXT
);

CREATE TABLE concept_prereq (
    concept_id  TEXT NOT NULL REFERENCES concept(id),
    prereq_id   TEXT NOT NULL REFERENCES concept(id),
    PRIMARY KEY (concept_id, prereq_id)
);

CREATE TABLE card_state (
    concept_id     TEXT PRIMARY KEY REFERENCES concept(id),
    stability      REAL NOT NULL DEFAULT 0,
    difficulty     REAL NOT NULL DEFAULT 5,
    last_review    TEXT,
    due            TEXT,
    reps           INTEGER NOT NULL DEFAULT 0,
    lapses         INTEGER NOT NULL DEFAULT 0,
    state          TEXT NOT NULL DEFAULT 'new'
);

CREATE TABLE interaction (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id      INTEGER NOT NULL REFERENCES session(id),
    concept_id      TEXT NOT NULL REFERENCES concept(id),
    seed            INTEGER NOT NULL,
    problem_kind    TEXT NOT NULL,
    params_json     TEXT NOT NULL,
    correct_answer  TEXT NOT NULL,
    user_answer     TEXT,
    is_correct      INTEGER,
    grade           INTEGER,
    elapsed_ms      INTEGER,
    shown_at        TEXT NOT NULL,
    answered_at     TEXT
);

CREATE TABLE session (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at  TEXT NOT NULL,
    ended_at    TEXT,
    note        TEXT
);

CREATE TABLE readiness_snapshot (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    taken_at      TEXT NOT NULL,
    score         REAL NOT NULL,
    detail_json   TEXT
);

CREATE INDEX idx_interaction_concept ON interaction(concept_id);
CREATE INDEX idx_interaction_session ON interaction(session_id);
```

`card_state.state` values: `new | learning | review | relearning`

## 2. Grade → correctness mapping

| Outcome | Grade | FSRS meaning |
|---|---|---|
| Wrong | 1 | Again |
| Correct but slow (> p75 time for that concept) | 2 | Hard |
| Correct, normal speed | 3 | Good |
| Correct and fast (< p25 time) | 4 | Easy |

Store both `is_correct` and `grade` so you can re-derive the policy later without losing
raw signal.

## 3. Reproducibility contract

Any served problem must be fully reconstructable from
`(problem_kind, params_json, seed)`. The generator is a pure function:

```
generate(kind, ask, params, seed) -> Problem(statement, correct_answer, distractors)
```

**Never** rely on a stored rendered string as the only record — store the inputs.

## 4. DKT training view (derived, not stored)

The DKT trainer reads `interaction` ordered by `(session_id, id)` and emits, per session,
a sequence of `(concept_index, is_correct)` pairs. `concept_index` is a stable integer
assigned from a sorted list of concept ids (persist this mapping as
`engine/tracing/concept_index.json` so a retrained model stays aligned with history).

## 5. Pydantic models (sketch)

```python
class Problem(BaseModel):
    item_id: int
    concept_id: str
    statement: str
    choices: list[str] | None      # None => free-response numeric

class AnswerIn(BaseModel):
    item_id: int
    user_answer: str
    elapsed_ms: int

class AnswerOut(BaseModel):
    is_correct: bool
    correct_answer: str
    note: str | None               # misconception note (deterministic), present if wrong
    solution_steps: list[str]      # worked solution (deterministic)
    next_review_at: str            # ISO

class ConceptState(BaseModel):
    concept_id: str
    stability: float
    retrievability: float          # computed from stability + elapsed
    dkt_p_correct: float | None    # None until DKT trained
    mastered: bool
```
