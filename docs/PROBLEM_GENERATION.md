# Problem Generation

The problem generator is the **correctness backbone** of the system. It produces
unlimited novel problems with **provably-correct answers computed in Python** — never
improvised. For Exam P this works exceptionally well because almost every problem is
computational with a closed-form answer.

## 1. Contract (pure, reproducible)

```python
def generate(kind: str, ask: str, params: dict, seed: int) -> Problem
```

- **Deterministic**: same `(kind, ask, params, seed)` → identical problem + answer.
- **Self-contained answer**: the generator computes `correct_answer` via `scipy.stats`
  or a closed-form expression. No network, no LLM.
- Returns `Problem(statement, correct_answer, choices|None, params, seed)`.

```python
@dataclass
class Problem:
    kind: str
    ask: str
    statement: str
    correct_answer: float | str
    choices: list[str] | None     # None => numeric free response
    tolerance: float = 1e-3       # for grading free-response numerics
    params: dict
    seed: int
```

## 2. How a generator is built (worked example: binomial)

```python
from scipy.stats import binom
import numpy as np

def gen_binomial(ask: str, ranges: dict, seed: int) -> Problem:
    rng = np.random.default_rng(seed)
    n = int(rng.integers(ranges["n"][0], ranges["n"][1] + 1))
    p = round(float(rng.uniform(*ranges["p"])), 2)
    k = int(rng.integers(0, n + 1))

    if ask == "pmf_eq":
        ans = float(binom.pmf(k, n, p))
        stmt = f"X ~ Binomial(n={n}, p={p}). Find P(X = {k})."
    elif ask == "cdf_le":
        ans = float(binom.cdf(k, n, p))
        stmt = f"X ~ Binomial(n={n}, p={p}). Find P(X ≤ {k})."
    elif ask == "cdf_ge":
        ans = float(binom.sf(k - 1, n, p))
        stmt = f"X ~ Binomial(n={n}, p={p}). Find P(X ≥ {k})."
    elif ask == "mean":
        ans = n * p
        stmt = f"X ~ Binomial(n={n}, p={p}). Find E[X]."
    elif ask == "variance":
        ans = n * p * (1 - p)
        stmt = f"X ~ Binomial(n={n}, p={p}). Find Var(X)."

    return Problem(
        "binomial", ask, stmt, round(ans, 4),
        choices=make_distractors(ans, ask),
        tolerance=1e-3,
        params={"n": n, "p": p, "k": k},
        seed=seed,
    )
```

Every `kind` in the seed graph maps to one such function. SciPy covers the distribution
math (`binom`, `poisson`, `geom`, `nbinom`, `hypergeom`, `norm`, `expon`, `gamma`,
`uniform`, `beta`, `lognorm`, `chi2`).

## 3. Distractor generation (for multiple choice)

Good distractors target *specific misconceptions*, which makes wrong answers diagnostic:

| Misconception | Distractor recipe |
|---|---|
| `≤` vs `≥` confusion | the complementary tail probability |
| forgot to subtract from 1 | `1 − answer` |
| std dev vs variance | `sqrt(answer)` / `answer²` |
| off-by-one in support | recompute at `k±1` |
| mean/variance swap | the other moment's value |

```python
def make_distractors(ans: float, ask: str, rng=None) -> list[str]:
    # produce 3 plausible-but-wrong options keyed to the misconceptions above,
    # dedupe, shuffle with the correct answer
    ...
```

When a learner picks a distractor, log *which* one — it tells the feedback layer exactly
what error to address.

> Support both **multiple choice** (fast, distractor-diagnostic) and
> **free-response numeric** (grade by `abs(user − answer) ≤ tolerance`). Exam P is MC,
> so default to MC but keep free-response for drilling.

## 4. Generators that need a scenario

Some `kind`s build a small word-problem scenario:

- **`bayes`** — sample priors P(Hᵢ) summing to 1 and likelihoods P(E|Hᵢ); compute the
  posterior. Wrap in a templated cover story (disease test, factory defects, urns).
- **`conditional` / `independence`** — sample a consistent joint table, ask a conditional
  or an independence check.
- **`clt`** — sample a base distribution with known mean/variance and a sample size `n`;
  ask a probability about the sum/mean using the normal approximation.
- **`order_statistics`** — given an iid sample from a simple distribution, ask about
  min/max via `F_max=F^n`, `F_min=1−(1−F)^n`.

Keep cover stories in a small template bank. Surface variety + fixed structure =
*interleaving without changing difficulty*.

## 5. Difficulty control

Difficulty rises by (a) widening parameter ranges, (b) choosing harder `ask` variants
(e.g. `cdf_ge` and percentile inversions are harder than `mean`), and (c) requiring a
transformation before the distribution step. Expose a `difficulty: 1..3` hint that
narrows/widens ranges and biases `ask` selection.

## 6. Module layout & tests

```
engine/generation/
├── base.py           — Problem dataclass, generate() dispatcher, distractor helpers
├── discrete.py       — binomial, poisson, geometric, negbinom, hypergeom, uniform...
├── continuous.py     — normal, exponential, gamma, uniform, beta, lognormal, chi2...
├── probability.py    — set/axioms/conditional/independence/bayes/counting
├── multivariate.py   — joint, marginal, conditional, covariance, clt, order stats...
└── templates.py      — cover-story banks for scenario problems
```

**Test requirement (non-negotiable):** every generator has unit tests asserting the
computed `correct_answer` against an independent hand/SciPy calculation for fixed seeds.
A wrong answer key trains the learner *and* the DKT model on a lie. Use property tests
(`hypothesis`) to assert invariants, e.g. for a CDF generator `0 ≤ answer ≤ 1`.
