# Feedback — Deterministic (No LLM)

Feedback is **computed, not generated**. Because every problem is produced by a generator
that already knows the closed-form answer and the sampled parameters, the system can emit
a correct worked solution and a precise diagnosis of the student's specific error —
instantly, with no model, no VRAM, and no chance of a misleading explanation.

For a finite computational domain like Exam P this is strictly better than a local LLM:
always correct, zero latency, frees the GPU entirely for DKT, and bounded/testable.

> There is **no LLM in the core**. Optional generative/retrieval add-ons are deferred to
> Phase 7 and described in §6 — only build them if templates prove insufficient while you
> actually study.

## 1. Two-part feedback

Every answered problem produces up to two pieces, both deterministic:

1. **Misconception note** (only when wrong) — names the *specific* error, derived from
   *which distractor* the student picked. One or two sentences.
2. **Worked solution** — the canonical method applied to the student's exact numbers,
   shown step by step. Forced on a wrong answer; collapsible/optional on a correct one.

```
Wrong  → misconception note  +  full worked solution
Right  → "Correct" + optional (collapsible) worked solution
```

## 2. Worked-solution generator (the key idea)

The answer and the solution come from **one source of truth**. The generator's compute
function returns the answer *and the intermediate quantities*; the solution template
formats those intermediates into steps. They cannot drift apart.

```python
@dataclass
class Solved:
    answer: float
    steps: list[str]          # rendered solution lines (text/LaTeX)
    intermediates: dict       # named values used in the steps

def solve_binomial_pmf(n: int, p: float, k: int) -> Solved:
    from scipy.stats import binom
    from math import comb
    nCk = comb(n, k)
    pk  = p ** k
    qnk = (1 - p) ** (n - k)
    ans = binom.pmf(k, n, p)
    steps = [
        rf"P(X = {k}) = \binom{{{n}}}{{{k}}} \, p^{k} (1-p)^{{{n-k}}}",
        rf"= {nCk} \cdot {p}^{k} \cdot {1-p:.2f}^{{{n-k}}}",
        rf"= {nCk} \cdot {pk:.5f} \cdot {qnk:.5f}",
        rf"= {ans:.4f}",
    ]
    return Solved(round(ans, 4), steps, {"nCk": nCk, "pk": pk, "qnk": qnk})
```

One `solve_*` per `(kind, ask)`. ~40 generators × a few `ask` variants → 100–150 small,
pure, testable functions. Bounded work, done once.

## 3. Misconception taxonomy (distractor → note)

| Tag | Triggered by choosing… | Note (template) |
|---|---|---|
| `complement` | `1 − answer` distractor | "You found the complement. The question asks P(A), not P(Aᶜ); subtract from 1." |
| `tail_flip` | the opposite-tail probability | "You computed P(X ≤ k); the question asks P(X ≥ k). Note P(X ≥ k) = 1 − P(X ≤ k−1)." |
| `var_sd_swap` | `sqrt(answer)` or `answer²` | "You reported the standard deviation, not the variance (or vice versa)." |
| `mean_var_swap` | the other moment | "That's the mean; the question asks for the variance (or vice versa)." |
| `off_by_one` | value at `k±1` | "Check the support boundary — you're off by one in the count." |
| `forgot_independence` | product when not independent | "You multiplied probabilities, but these events aren't independent here." |
| `ignored_without_replacement` | binomial answer on a hypergeometric setup | "Sampling is without replacement — hypergeometric, not binomial." |
| `wrong_param_form` | rate vs. mean confusion (exponential) | "Watch the parameterization: λ is the rate; the mean is 1/λ." |

Free-response wrong answers (no distractor chosen) fall back to a generic note plus the
full worked solution.

## 4. Learning design (why this is optimal, not just cheap)

- **Attempt-first, then feedback** — the student commits an answer before seeing anything
  (the retrieval/testing effect).
- **Immediate corrective feedback** — instant, because nothing is generated.
- **Worked-example effect** — showing the correct method right after a failed attempt is
  one of the best-supported interventions for novices.
- **Error-correction loop** — after a wrong answer on concept C, the scheduler should
  re-surface a *fresh problem of the same `(kind, ask)`* soon (next 1–3 items). This is a
  cheap, high-value link between `feedback/` and `scheduler/policy.py`.

None of these need an LLM. Several are *harder* to do well with one.

## 5. Module layout & tests

```
engine/feedback/
├── solve.py          — solve_<kind>_<ask>() -> Solved (steps + intermediates)
├── render.py         — Solved -> client payload (LaTeX/text)
├── misconceptions.py — distractor tag -> note template, + generic fallback
└── compose.py        — (problem, user_answer, distractor_tag) -> {note?, solution}
```

**Tests (non-negotiable):**
- **Cross-check invariant:** the final step value of every `solve_*` equals the
  generator's `correct_answer` for the same `(params, seed)`. This single test guards
  both the answer generator and the solution generator — if they disagree, one is wrong.
- Every misconception tag has a note; no distractor can be produced without a mapped tag.
- Property test: rendered steps contain the problem's parameter values.

## 6. Optional add-ons (Phase 7 only — do NOT build for the MVP)

Build these *only* if, while studying, you find templates genuinely insufficient:

1. **Authored concept explainers** — a short written explanation per graph node. Zero
   runtime cost, no model.
2. **Embedding retrieval over your own notes** ("RAG without the G") — embed your notes
   with `sentence-transformers` (small, CPU-fine), semantic-search for the passage that
   answers a typed question. No generation; deterministic and fast.
3. **Generative LLM** (the original Ollama path) — only if you want true free-form
   conversational tutoring. If added, keep the hard rule: the model is handed the verified
   answer and never recomputes; it only phrases. Treat as a last resort.
