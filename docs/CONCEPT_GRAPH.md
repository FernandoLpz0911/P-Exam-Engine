# Concept Graph

The concept graph is the backbone of the system. Nodes are atomic, testable concepts;
directed edges are prerequisite dependencies. The scheduler walks this graph to decide
what is *unlocked* (prerequisites mastered) and what is *highest-yield* (exam weight ×
weakness).

The starter graph for Exam P ships in [`../data/concept_graph.seed.json`](../data/concept_graph.seed.json).

## 1. Node schema

```jsonc
{
  "id": "uv.binomial",              // stable, namespaced, snake/dot-case
  "name": "Binomial distribution",
  "category": "univariate",          // general | univariate | multivariate
  "exam_weight_tier": 3,             // 1 (minor) … 3 (heavily tested) — see §3
  "prerequisites": ["gp.combinatorics", "uv.expectation", "uv.variance"],
  "summary": "PMF, mean np, variance np(1-p); sum of n iid Bernoulli.",
  "generator": {                     // drives the algorithmic problem generator
    "kind": "binomial",              // maps to a generator in engine/generation
    "params": {                      // sampling ranges for problem variety
      "n":  [5, 25],
      "p":  [0.1, 0.9],
      "ask": ["pmf_eq", "cdf_le", "cdf_ge", "mean", "variance"]
    }
  }
}
```

Notes:
- `generator` is **optional**. Conceptual nodes (e.g. `uv.mgf`) without a closed-form
  numeric generator can be `null`; they're tested by appearing as a sub-step inside a
  distribution problem.
- `prerequisites` may cross categories. Cycles are illegal — the loader must reject them.

## 2. Graph-level schema

```jsonc
{
  "exam": "SOA Exam P",
  "version": "2024-syllabus",
  "weight_bands": {                  // SOA published ranges — readiness weighting
    "general":      [0.10, 0.17],
    "univariate":   [0.40, 0.47],
    "multivariate": [0.40, 0.47]
  },
  "nodes": [ /* node objects */ ]
}
```

## 3. Exam-weight tiers

SOA publishes weight *bands per category*, not per concept. Tiers approximate
within-category importance so the scheduler can prioritize:

| Tier | Meaning | Examples |
|---|---|---|
| 3 | Heavily/recurrently tested | normal, exponential, Bayes, conditional expectation, CLT |
| 2 | Regularly tested | binomial, Poisson, gamma, covariance, transformations |
| 1 | Appears but minor | discrete uniform, beta, Pareto, Weibull, moment inequalities |

The **readiness score** combines category bands (authoritative) with per-concept tiers
(heuristic). Treat tiers as a tunable prior, not ground truth.

## 4. Exam P concept map (what the seed encodes)

**General Probability** (band 10–17%)
set theory → axioms → conditional probability → independence → Bayes' theorem;
combinatorics → counting-based probability.

**Univariate Random Variables** (band 40–47%)
RV basics (PMF/PDF/CDF) → expectation → variance → moments → MGF; transformations;
percentiles.
- *Discrete:* Bernoulli, binomial, geometric, negative binomial, hypergeometric,
  Poisson, discrete uniform.
- *Continuous:* continuous uniform, exponential, gamma, normal, beta, lognormal,
  chi-square, Pareto, Weibull.

**Multivariate Random Variables** (band 40–47%)
joint → marginal → conditional distributions → independence of RVs; covariance →
correlation; expectation of functions of several RVs; conditional & double expectation;
law of total variance; distributions of sums (MGF method); multivariate transformations
(Jacobian); order statistics; Central Limit Theorem.

## 5. How the scheduler uses the graph

1. **Unlocking:** a concept is *available* once all its prerequisites cross a mastery
   threshold (FSRS stability above a cutoff, or DKT P(correct) above a threshold).
2. **Frontier learning:** prefer concepts at the edge of competence — prerequisites met,
   the concept itself weak. This implements *desirable difficulty*.
3. **Yield ranking:** among available concepts, rank by `weakness × exam_weight`.
   Weakness = `1 − retrievability` (FSRS) or `1 − P(correct)` (DKT, once trained).
4. **Interleaving:** the picker mixes categories within a session rather than blocking.

## 6. Maintaining the graph

- Adding an exam later (FM, MFE, …) = a new graph file + new generators. The engine is
  exam-agnostic; only `data/*.seed.json` and `engine/generation` are exam-specific.
- Keep node `id`s stable — they are foreign keys in the interaction log and the DKT
  input encoding. Renaming an id breaks historical data and the trained model's mapping.
