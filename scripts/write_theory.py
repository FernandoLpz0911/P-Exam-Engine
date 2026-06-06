#!/usr/bin/env python3
"""Write data/concept_theory.json — full pedagogical theory for all 44 Exam P concepts.

Format per concept:
  ## Why this concept exists      (motivation / real-world use)
  ## Intuition                    (non-formula explanation)
  ## The Formula                  (key math)
  ### Worked Example              (concrete numbers, 3-5 steps)
  ## Key Properties               (table or bullets)
  ## Exam Gotchas                 (what Exam P specifically tests)
"""
import json
from pathlib import Path

THEORY: dict[str, str] = {}

# ── General Probability ──────────────────────────────────────────────────────

THEORY["gp.set_theory"] = r"""## Why This Exists

Before we can talk about probabilities we need a language for events.
Set theory is that language: events are sets of outcomes, and combining
events means combining sets.

## Intuition

Think of a Venn diagram. The sample space $\Omega$ is the whole rectangle.
Each event is a bubble inside it. Union $A \cup B$ is everything inside
either bubble. Intersection $A \cap B$ is the overlap. Complement $A^c$
is everything outside the bubble.

## The Formulas

**Complement:** $P(A^c) = 1 - P(A)$

**Addition rule (union):**

$$P(A \cup B) = P(A) + P(B) - P(A \cap B)$$

You subtract the overlap because it gets counted twice.

**Three-event inclusion-exclusion:**

$$P(A \cup B \cup C) = P(A)+P(B)+P(C) - P(A\cap B) - P(A\cap C) - P(B\cap C) + P(A\cap B\cap C)$$

**De Morgan's laws:**
- $(A \cup B)^c = A^c \cap B^c$ — "not (A or B)" = "not A and not B"
- $(A \cap B)^c = A^c \cup B^c$ — "not (A and B)" = "not A or not B"

### Worked Example

In a class, 60% of students passed Math, 50% passed English, and 30% passed both.
What fraction passed at least one subject?

$$P(M \cup E) = 0.60 + 0.50 - 0.30 = 0.80$$

What fraction passed neither?

$$P(M^c \cap E^c) = P((M \cup E)^c) = 1 - 0.80 = 0.20$$

## Key Properties

| Expression | Meaning |
|---|---|
| $A \cap B = \emptyset$ | Mutually exclusive — no overlap |
| $A \subset B$ | Every outcome in $A$ is also in $B$ |
| $A \cup A^c = \Omega$ | The whole space |
| $A \cap A^c = \emptyset$ | Empty set |

## Exam Gotchas

- "Neither A nor B" is **not** $1 - P(A) - P(B)$. Use the complement of the union.
- With three events, the triple intersection term is **added back** (not subtracted).
- De Morgan is commonly tested in reverse: you're given $P(A^c \cup B^c)$ and
  need to recognize it equals $P((A \cap B)^c) = 1 - P(A \cap B)$."""

THEORY["gp.combinatorics"] = r"""## Why This Exists

Many probability problems reduce to counting: how many ways can something happen?
Combinatorics gives you the tools to count without listing every possibility.

## Intuition

Imagine filling slots. If you have 5 candidates for 3 positions and order matters
(president, vice-president, secretary), you choose 5 ways for the first slot,
4 for the second, 3 for the third: $5 \times 4 \times 3 = 60$.
If order doesn't matter (just pick a committee of 3), divide out the $3! = 6$
ways to arrange the chosen 3: $60 / 6 = 10$.

## The Formulas

**Factorial:** $n! = n \times (n-1) \times \cdots \times 1$, with $0! = 1$

**Permutation** (order matters, choose $r$ from $n$):

$$P(n,r) = \frac{n!}{(n-r)!}$$

**Combination** (order doesn't matter, choose $r$ from $n$):

$$\binom{n}{r} = \frac{n!}{r!\,(n-r)!}$$

**Multinomial** (partition $n$ into groups of sizes $n_1, n_2, \ldots, n_k$):

$$\frac{n!}{n_1!\, n_2!\cdots n_k!}$$

### Worked Example

A committee of 3 is chosen from 8 people. How many ways?

$$\binom{8}{3} = \frac{8!}{3!\,5!} = \frac{8 \times 7 \times 6}{3 \times 2 \times 1} = 56$$

A license plate uses 3 letters then 3 digits (repetition allowed). How many plates?

$$26^3 \times 10^3 = 17{,}576{,}000$$

## Key Properties

| Scenario | Formula | Order? |
|---|---|---|
| Arrange all $n$ distinct items | $n!$ | Yes |
| Choose $r$ from $n$, order matters | $P(n,r)$ | Yes |
| Choose $r$ from $n$, order irrelevant | $\binom{n}{r}$ | No |
| Partition into labeled groups | Multinomial | N/A |

## Exam Gotchas

- **The key question:** does swapping two chosen items give a different outcome?
  If yes → permutation. If no → combination.
- $\binom{n}{r} = \binom{n}{n-r}$: choosing 3 to keep is the same count as
  choosing 3 to exclude from $n$.
- Multinomial: the denominator has one factorial **per group**, not per person."""

THEORY["gp.axioms"] = r"""## Why This Exists

Probability needs a rigorous foundation so that every calculation is consistent.
Kolmogorov's axioms are three simple rules that everything else follows from.

## Intuition

Think of probability as "weight". Each outcome in the sample space $\Omega$
has a non-negative weight. The total weight of everything is 1. Combining
non-overlapping events just adds their weights.

## The Formulas

**Kolmogorov's three axioms:**
- $P(A) \geq 0$ for every event $A$
- $P(\Omega) = 1$
- If $A \cap B = \emptyset$: $P(A \cup B) = P(A) + P(B)$

**Derived rules (proved from the axioms):**

$$P(\emptyset) = 0$$

$$P(A^c) = 1 - P(A)$$

$$P(A \cup B) = P(A) + P(B) - P(A \cap B)$$

$$\text{If } A \subset B \text{ then } P(A) \leq P(B)$$

### Worked Example

You draw one card from a standard deck. Let $A$ = "red card", $B$ = "ace".

$$P(A) = 26/52 = 1/2, \quad P(B) = 4/52 = 1/13$$

$$P(A \cap B) = 2/52 \quad \text{(red aces)}$$

$$P(A \cup B) = 1/2 + 1/13 - 2/52 = 26/52 + 4/52 - 2/52 = 28/52 \approx 0.538$$

## Key Properties

| Term | Meaning |
|---|---|
| Sample space $\Omega$ | All possible outcomes |
| Event | Any subset of $\Omega$ |
| Mutually exclusive | $A \cap B = \emptyset$ |
| Exhaustive | $A_1 \cup A_2 \cup \cdots = \Omega$ |

## Exam Gotchas

- **Mutually exclusive $\neq$ independent.** Mutually exclusive events with
  positive probability are actually *never* independent (knowing one occurred
  tells you the other didn't).
- For mutually exclusive events $P(A \cup B) = P(A) + P(B)$ — no subtraction.
  For general events you must subtract $P(A \cap B)$."""

THEORY["gp.conditional"] = r"""## Why This Exists

When we learn that some event $B$ has occurred, the entire probability space
collapses to $B$. Conditional probability formalizes this update.

## Intuition

Imagine $\Omega$ is a table of 100 people. $B$ is "has a college degree" —
say 40 people. Now restrict your attention to those 40. Within that group,
ask "how many have a high income?" That fraction within the $B$ group is
$P(A \mid B)$.

## The Formulas

**Definition:**

$$P(A \mid B) = \frac{P(A \cap B)}{P(B)}, \quad P(B) > 0$$

**Multiplication rule** (rearranging the definition):

$$P(A \cap B) = P(A \mid B)\cdot P(B) = P(B \mid A)\cdot P(A)$$

**Chain rule for three events:**

$$P(A \cap B \cap C) = P(A)\cdot P(B \mid A)\cdot P(C \mid A \cap B)$$

### Worked Example

In a group, 30% smoke, and 20% both smoke and have lung disease.
What fraction of smokers have lung disease?

$$P(\text{disease} \mid \text{smoke}) = \frac{P(\text{disease} \cap \text{smoke})}{P(\text{smoke})} = \frac{0.20}{0.30} = \frac{2}{3} \approx 0.667$$

## Key Properties

- Conditioning re-normalizes: $P(\Omega \mid B) = 1$ (within $B$, certainty still sums to 1)
- $P(A \mid A) = 1$
- $P(A^c \mid B) = 1 - P(A \mid B)$

## Exam Gotchas

- $P(A \mid B) \neq P(B \mid A)$ — **never** swap the conditioning without justification.
  This is the most common error in Bayes problems.
- The denominator is $P(B)$, not 1. You're rescaling to the world where $B$ occurred.
- "Given that" and "among those who" and "of the" are all conditioning signals."""

THEORY["gp.independence"] = r"""## Why This Exists

Sometimes knowing one event occurred gives you zero information about another.
Independence is the formal version of "these two things have nothing to do with
each other," and it drastically simplifies probability calculations.

## Intuition

Flip a fair coin twice. The first flip landing heads tells you nothing about the
second flip. Each flip is unaffected by the other — they're independent.
Formally: $P(\text{heads on flip 2} \mid \text{heads on flip 1}) = P(\text{heads on flip 2}) = 1/2$.

## The Formulas

**Definition — $A$ and $B$ are independent if and only if:**

$$P(A \cap B) = P(A)\cdot P(B)$$

**Equivalently:**

$$P(A \mid B) = P(A) \qquad \text{(conditioning on } B \text{ changes nothing)}$$

**Mutual independence of three events** — all four conditions must hold:

$$P(A\cap B) = P(A)P(B), \quad P(A\cap C) = P(A)P(C), \quad P(B\cap C) = P(B)P(C)$$

$$P(A\cap B\cap C) = P(A)P(B)P(C)$$

### Worked Example

A bag has 4 red and 6 blue balls. Draw one, note color, **replace** it, draw again.
Are the two draws independent?

With replacement: the second draw's probabilities are unchanged by the first.
$P(\text{R}_2 \mid \text{R}_1) = 4/10 = P(\text{R}_2)$. **Yes, independent.**

Remove the "with replacement" and they become dependent (the first draw changes
what's left in the bag).

## Key Properties

| Fact | Why it matters |
|---|---|
| Independent $\Rightarrow P(A\cap B) = P(A)P(B)$ | Lets you multiply probabilities |
| Independent $\Rightarrow \text{Cov}(X,Y) = 0$ | Simplifies variance of sums |
| $A$ and $B$ mutually exclusive, both positive prob $\Rightarrow$ **dependent** | Knowing one occurred rules out the other |

## Exam Gotchas

- **Pairwise independent $\not\Rightarrow$ mutually independent.** All four conditions
  must hold for three events.
- Replacing vs. not replacing: replacement creates independence; no replacement creates
  dependence (use Hypergeometric).
- In a problem with "iid" (independent, identically distributed): you can multiply
  probabilities and add variances directly."""

THEORY["gp.bayes"] = r"""## Why This Exists

You observe evidence. You want to update your belief about an underlying hypothesis.
Bayes' theorem is the exact mathematical rule for doing this update correctly.

## Intuition

Imagine a disease that affects 1% of people. A test is 95% accurate (sensitivity)
and 90% specific. You test positive. How likely are you to have the disease?

Your gut says "95% likely" — that's wrong. Most positive tests are false positives
because the disease is rare. Bayes corrects for this by weighing the test result
against the prior probability of having the disease.

## The Formulas

**Law of total probability** (denominator of Bayes):

$$P(B) = \sum_{i} P(B \mid H_i)\,P(H_i) \quad \text{over a partition } \{H_i\}$$

**Bayes' theorem:**

$$P(H_i \mid B) = \frac{P(B \mid H_i)\,P(H_i)}{P(B)}$$

Posterior = $\dfrac{\text{likelihood} \times \text{prior}}{\text{normalizing constant}}$

### Worked Example

1% of people have disease $D$. Test sensitivity $P(+\mid D) = 0.95$.
Specificity $P(-\mid D^c) = 0.90$, so false-positive rate $P(+\mid D^c) = 0.10$.

**Step 1** — Total probability of testing positive:

$$P(+) = P(+\mid D)\,P(D) + P(+\mid D^c)\,P(D^c) = 0.95(0.01) + 0.10(0.99) = 0.1085$$

**Step 2** — Bayes:

$$P(D \mid +) = \frac{0.95 \times 0.01}{0.1085} \approx 0.0876 \approx 8.8\%$$

Only 8.8% despite a 95%-accurate test. The rarity of the disease dominates.

## Exam Strategy

Draw a probability tree: root → hypotheses $H_i$ → observations $B$ at leaves.
Total probability = sum of all leaf paths that lead to $B$.

## Exam Gotchas

- Don't skip the denominator. $P(H_i \mid B) \propto P(B \mid H_i)P(H_i)$, but you
  must normalize.
- "What is the probability that the person has X, given they tested positive?" always
  requires Bayes. Don't confuse it with the given sensitivity.
- Multiple hypotheses: sum **all** branches in the denominator, not just two."""

THEORY["gp.counting_prob"] = r"""## Why This Exists

The simplest probability model: all outcomes are equally likely. Then probability
reduces to counting — a fraction of equally-sized pieces.

## Intuition

Roll a fair die. Six outcomes, all equally likely. The probability of rolling
an even number is 3/6 because exactly 3 of the 6 equally-likely faces are even.
No calculus needed — just count.

## The Formula

$$P(\text{event}) = \frac{\text{number of favorable outcomes}}{\text{total number of outcomes}}$$

Both numerator and denominator must count in the **same way** (ordered or unordered).

### Worked Example

A committee of 4 is chosen randomly from 6 men and 4 women. What's the
probability that exactly 2 are women?

**Total ways** to choose 4 from 10:

$$\binom{10}{4} = 210$$

**Favorable ways** (2 women from 4, 2 men from 6):

$$\binom{4}{2}\binom{6}{2} = 6 \times 15 = 90$$

$$P = \frac{90}{210} = \frac{3}{7} \approx 0.429$$

## Key Properties

- Works only when outcomes are **equally likely** (fair coin, shuffled deck, etc.)
- "At least one" is almost always easier as $1 - P(\text{none})$

## Exam Gotchas

- Ordered count in numerator but unordered in denominator (or vice versa) gives the
  wrong answer. Decide first whether you're counting ordered arrangements or
  unordered selections — then be consistent.
- "At least one" of a kind: $1 - P(0 \text{ of that kind})$ is almost always cleaner
  than adding up $P(1) + P(2) + \cdots$."""

# ── Univariate Distributions ─────────────────────────────────────────────────

THEORY["uv.rv_basics"] = r"""## Why This Exists

A random variable (RV) is a number assigned to each outcome of a random experiment.
Instead of tracking the sample space directly, we track the RV's probability distribution
— how probability is spread over its possible values.

## Intuition

Roll a die. The random variable $X$ = "face showing up" takes values 1–6.
We describe $X$ by listing $P(X=k)$ for each $k$ — its probability mass function (PMF).
For continuous quantities (like a waiting time), no single value has positive
probability; instead we describe how probability is spread across intervals
using a probability density function (PDF).

## The Formulas

**Discrete PMF:** $p(x) = P(X = x)$
- Valid if $p(x) \geq 0$ and $\sum_x p(x) = 1$

**Continuous PDF:** $f(x)$
- Valid if $f(x) \geq 0$ and $\int_{-\infty}^{\infty} f(x)\,dx = 1$
- $P(a < X < b) = \int_a^b f(x)\,dx$
- For continuous $X$: $P(X = c) = 0$ always

**CDF (both types):**

$$F(x) = P(X \leq x)$$

For continuous $X$: $f(x) = F'(x)$ and $P(a < X < b) = F(b) - F(a)$

### Worked Example

$f(x) = cx^2$ for $x \in [0, 2]$, zero elsewhere. Find $c$.

Set $\int_0^2 cx^2\,dx = 1$:

$$c \cdot \frac{x^3}{3}\Big|_0^2 = c\cdot\frac{8}{3} = 1 \implies c = \frac{3}{8}$$

Find $P(1 < X < 2)$:

$$\int_1^2 \frac{3}{8}x^2\,dx = \frac{3}{8}\cdot\frac{x^3}{3}\Big|_1^2 = \frac{1}{8}(8-1) = \frac{7}{8}$$

## Key Properties

| | Discrete | Continuous |
|---|---|---|
| Point probability | $p(x) = P(X=x)$ | $P(X=c) = 0$ |
| Interval probability | $\sum_{a\leq x\leq b} p(x)$ | $\int_a^b f(x)\,dx$ |
| CDF derivative | not applicable | $f(x) = F'(x)$ |

## Exam Gotchas

- "Find the constant $c$ such that $f$ is a valid pdf": always set the total integral to 1.
- For continuous distributions, $P(X < a) = P(X \leq a)$ — endpoints don't matter.
- CDF is non-decreasing, right-continuous, limits 0 and 1."""

THEORY["uv.expectation"] = r"""## Why This Exists

The expected value (mean) of a random variable is its long-run average. If you ran
the experiment millions of times, the sample mean would converge to $E[X]$.
It's also the "center of mass" of the distribution.

## Intuition

$E[X]$ is a weighted average of all possible values, weighted by their probabilities.
For a fair die: $E[X] = 1(1/6) + 2(1/6) + \cdots + 6(1/6) = 3.5$. You never
roll 3.5, but after many rolls the average is 3.5.

## The Formulas

**Discrete:** $E[X] = \sum_x x\,p(x)$

**Continuous:** $E[X] = \int_{-\infty}^{\infty} x\,f(x)\,dx$

**Linearity** (always true, no independence needed):

$$E[aX + b] = a\,E[X] + b$$

$$E[X + Y] = E[X] + E[Y]$$

**LOTUS** (Law of the Unconscious Statistician):

$$E[g(X)] = \int g(x)\,f(x)\,dx$$

No need to find the density of $g(X)$ — just replace $x$ with $g(x)$ inside the integral.

### Worked Example

$X$ has PDF $f(x) = 2x$ on $[0, 1]$. Find $E[X]$ and $E[X^2]$.

$$E[X] = \int_0^1 x \cdot 2x\,dx = \int_0^1 2x^2\,dx = \frac{2}{3}$$

$$E[X^2] = \int_0^1 x^2 \cdot 2x\,dx = \int_0^1 2x^3\,dx = \frac{1}{2}$$

## Exam Gotchas

- $E[g(X)] \neq g(E[X])$ in general. $E[X^2] \neq (E[X])^2$.
- $E[XY] = E[X]E[Y]$ only when $X$ and $Y$ are **independent**.
- Linearity requires no independence. $E[X+Y] = E[X]+E[Y]$ always."""

THEORY["uv.variance"] = r"""## Why This Exists

The mean tells you the center of the distribution. The variance tells you how
spread out it is — how much the values typically deviate from the center.
Variance (and its square root, the standard deviation) measure uncertainty.

## Intuition

Two factories both produce parts with mean diameter 10 mm. Factory A has variance
0.01 mm²; Factory B has variance 1 mm². Same mean — completely different quality.
The variance captures that A is tightly clustered while B is scattered.

## The Formulas

**Shortcut formula:**

$$\text{Var}(X) = E[X^2] - (E[X])^2$$

This is almost always faster than the definitional $E[(X-\mu)^2]$.

**Standard deviation:** $\text{SD}(X) = \sqrt{\text{Var}(X)}$

**Scaling rules:**

$$\text{Var}(aX + b) = a^2\,\text{Var}(X)$$

Adding a constant shifts the distribution — it doesn't change the spread.

**Independent sum:**

$$\text{Var}(X + Y) = \text{Var}(X) + \text{Var}(Y) \quad \text{if } X \perp Y$$

### Worked Example

$X$ has PDF $f(x) = 2x$ on $[0,1]$. From the previous concept: $E[X] = 2/3$, $E[X^2] = 1/2$.

$$\text{Var}(X) = \frac{1}{2} - \left(\frac{2}{3}\right)^2 = \frac{1}{2} - \frac{4}{9} = \frac{9}{18} - \frac{8}{18} = \frac{1}{18}$$

## Key Properties

| Rule | Formula |
|---|---|
| Definition | $E[(X-\mu)^2]$ |
| Shortcut | $E[X^2] - (E[X])^2$ |
| Scale | $\text{Var}(aX+b) = a^2\text{Var}(X)$ |
| Indep. sum | $\text{Var}(\sum X_i) = \sum\text{Var}(X_i)$ |

## Exam Gotchas

- **The shortcut $E[X^2] - (E[X])^2$ is used constantly.** Memorize it.
- $\text{Var}(aX) = a^2\text{Var}(X)$ — the coefficient is squared.
- $\text{SD}(aX) = |a|\,\text{SD}(X)$ — the coefficient is absolute value, not squared.
- $\text{Var}(X - Y) = \text{Var}(X) + \text{Var}(Y)$ when independent — subtraction
  doesn't subtract variances."""

THEORY["uv.moments"] = r"""## Why This Exists

Mean and variance are the first and second moments. Higher moments (third, fourth)
describe the shape of the distribution — its asymmetry and tail heaviness.
On Exam P, the key skill is computing $E[X^2]$ via the variance shortcut.

## Intuition

Moments are generalizations of averages. The $k$-th moment $E[X^k]$ measures
the "weight" at distance $x$ from the origin raised to the $k$-th power.
Central moments shift to measure distance from the mean instead.

## The Formulas

**$k$-th raw moment:** $\mu_k' = E[X^k]$

**$k$-th central moment:** $\mu_k = E[(X-\mu)^k]$

**The essential shortcut:**

$$E[X^2] = \text{Var}(X) + (E[X])^2$$

This is the most-used moment identity on Exam P. Given mean and variance,
you can immediately find $E[X^2]$ without integrating.

**Skewness** (shape asymmetry): $\mu_3 / \sigma^3$ — rarely computed on Exam P.

**Kurtosis** (tail heaviness): $\mu_4 / \sigma^4$ — rarely computed on Exam P.

### Worked Example

$X \sim \text{Exp}(\lambda = 2)$. So $E[X] = 1/2$ and $\text{Var}(X) = 1/4$.

Find $E[X^2]$:

$$E[X^2] = \text{Var}(X) + (E[X])^2 = \frac{1}{4} + \left(\frac{1}{2}\right)^2 = \frac{1}{4} + \frac{1}{4} = \frac{1}{2}$$

Now suppose a problem asks for $E[3X^2 - 4X + 1]$:

$$E[3X^2 - 4X + 1] = 3E[X^2] - 4E[X] + 1 = 3\cdot\frac{1}{2} - 4\cdot\frac{1}{2} + 1 = \frac{3}{2} - 2 + 1 = \frac{1}{2}$$

## Exam Gotchas

- The exam almost never asks you to compute skewness or kurtosis from scratch.
- $E[X^2] = \text{Var}(X) + (E[X])^2$ is used in nearly every problem where
  you need a second moment. If you see $E[X^2]$, reach for this formula first."""

THEORY["uv.mgf"] = r"""## Why This Exists

The moment generating function (MGF) is a single function that encodes all the
moments of a distribution. It also uniquely identifies distributions and makes
working with sums of independent variables easy.

## Intuition

$M(t) = E[e^{tX}]$ is the expected value of $e^{tX}$. Expand $e^{tX}$ as a
power series and you see that the coefficients of $t^k/k!$ are exactly the
moments $E[X^k]$. Differentiating $k$ times and setting $t=0$ extracts them.

## The Formulas

$$M_X(t) = E[e^{tX}], \quad t \in (-h, h)$$

**Extracting moments:**

$$E[X^k] = M_X^{(k)}(0) \qquad \text{(k-th derivative evaluated at } t=0\text{)}$$

**MGFs of key distributions:**

| Distribution | $M(t)$ | Domain |
|---|---|---|
| $N(\mu, \sigma^2)$ | $e^{\mu t + \sigma^2 t^2/2}$ | all $t$ |
| $\text{Exp}(\lambda)$ | $\dfrac{\lambda}{\lambda - t}$ | $t < \lambda$ |
| $\text{Pois}(\lambda)$ | $e^{\lambda(e^t - 1)}$ | all $t$ |
| $\text{Gamma}(\alpha, \theta)$ | $(1-\theta t)^{-\alpha}$ | $t < 1/\theta$ |
| $\text{Bin}(n, p)$ | $(1-p+pe^t)^n$ | all $t$ |

### Worked Example

$M_X(t) = \dfrac{2}{2-t}$ for $t < 2$. Find $E[X]$ and $\text{Var}(X)$.

Recognize this as Exponential with rate $\lambda = 2$ (since $M = \lambda/(\lambda-t)$).
So $E[X] = 1/2$, $\text{Var}(X) = 1/4$.

Alternatively, differentiate:

$$M'(t) = \frac{2}{(2-t)^2}, \quad M'(0) = \frac{2}{4} = \frac{1}{2} = E[X]$$

$$M''(t) = \frac{4}{(2-t)^3}, \quad M''(0) = \frac{4}{8} = \frac{1}{2} = E[X^2]$$

$$\text{Var}(X) = E[X^2] - (E[X])^2 = \frac{1}{2} - \frac{1}{4} = \frac{1}{4}$$

## Exam Gotchas

- The MGF uniquely identifies the distribution — if two RVs have the same MGF
  they have the same distribution.
- For a **sum of independent RVs**: $M_{X+Y}(t) = M_X(t) \cdot M_Y(t)$.
  This is how you prove sums of normals are normal, etc.
- The MGF may not exist for all $t$ (heavy-tailed distributions). Know the
  domain."""

THEORY["uv.transformations"] = r"""## Why This Exists

If $Y = g(X)$ for some known $X$, you need the distribution of $Y$.
Transformation techniques convert from the distribution of $X$ to the
distribution of $Y$ without starting from scratch.

## Intuition

Imagine you know the distribution of a machine's temperature $X$ in Celsius.
Someone asks for the distribution of $Y = 9X/5 + 32$ (Fahrenheit). You don't
need to re-derive everything — you just transform the distribution of $X$.

## The Two Methods

### Method 1: CDF Method (always works)

1. Write $F_Y(y) = P(Y \leq y) = P(g(X) \leq y)$
2. Solve the inequality for $X$, substitute $F_X$
3. Differentiate: $f_Y(y) = F_Y'(y)$

### Method 2: Change of Variables (monotone $g$)

If $g$ is strictly monotone (and thus invertible):

$$f_Y(y) = f_X\!\left(g^{-1}(y)\right) \cdot \left|\frac{d}{dy}g^{-1}(y)\right|$$

The $|d x/d y|$ factor is the **Jacobian** — it accounts for the "stretching"
of the transformation.

### Worked Example

$X \sim U(0,1)$, $Y = -\ln X$. Find the distribution of $Y$.

$g(x) = -\ln x$ is strictly decreasing. $x = e^{-y}$, $dx/dy = -e^{-y}$.

Support of $Y$: $x \in (0,1)$ maps to $y \in (0, \infty)$.

$$f_Y(y) = f_X(e^{-y})\cdot|{-e^{-y}}| = 1 \cdot e^{-y} = e^{-y}, \quad y > 0$$

This is $\text{Exp}(1)$. So $-\ln U \sim \text{Exp}(1)$ when $U \sim \text{Uniform}(0,1)$.

## Exam Gotchas

- Always state the **new support** — it changes under $g$.
- For a non-monotone $g$ (like $Y = X^2$ when $X$ can be negative), use the CDF
  method and sum contributions from each piece.
- The Jacobian is an absolute value — it must be positive."""

THEORY["uv.percentiles"] = r"""## Why This Exists

Percentiles describe where in the distribution a particular value lies.
The median splits it in half. Percentiles appear in risk quantification,
insurance premium setting, and exam questions about "find the value such that..."

## Intuition

The 90th percentile $x_{0.9}$ is the value where 90% of outcomes fall below.
If annual losses are distributed with some CDF $F$, then the 90th percentile
of loss is the threshold exceeded only 10% of the time — a key risk metric.

## The Formula

The **$p$-th percentile** $x_p$ satisfies:

$$F(x_p) = P(X \leq x_p) = p$$

To find $x_p$: **invert the CDF**.

**Median:** $p = 0.5$, solve $F(m) = 0.5$.

**Mode:** value where the density is maximized. Set $f'(x) = 0$ and check support endpoints.

### Quick Inversion Formulas

| Distribution | $p$-th percentile |
|---|---|
| $U(a,b)$ | $a + p(b-a)$ |
| $\text{Exp}(\lambda)$ | $-\ln(1-p)/\lambda$ |
| $\text{Exp}(\lambda)$ — survival form | $-\ln(p)/\lambda$ is the "top $(1-p)$ fraction" |

### Worked Example

$X \sim \text{Exp}(\lambda = 0.5)$. Find the median.

$$F(m) = 1 - e^{-0.5m} = 0.5 \implies e^{-0.5m} = 0.5 \implies m = \frac{\ln 2}{0.5} = 2\ln 2 \approx 1.386$$

## Exam Gotchas

- Median $\neq$ mean unless distribution is symmetric.
  For Exponential: median $= \ln 2 / \lambda \approx 0.693/\lambda < 1/\lambda = $ mean.
- "80th percentile" and "top 20%" refer to the same value.
- Mode: for continuous distributions, set $f'(x)=0$. For discrete, it's just the
  most probable value — no calculus."""

THEORY["uv.bernoulli"] = r"""## Why This Exists

The Bernoulli distribution is the simplest building block in probability: a
single trial with two outcomes. It underlies the Binomial, Geometric, and
Negative Binomial distributions.

## Intuition

One coin flip. One quality test. One patient either responding to treatment or not.
Any situation with exactly two outcomes and a fixed success probability is Bernoulli.

## The Formulas

$X \sim \text{Bernoulli}(p)$:

$$P(X=1) = p \quad \text{(success)}, \qquad P(X=0) = 1-p = q \quad \text{(failure)}$$

$$E[X] = p, \qquad \text{Var}(X) = p(1-p) = pq$$

**Why $\text{Var}(X) = pq$?** $E[X^2] = 1^2 \cdot p + 0^2 \cdot (1-p) = p$.
Then $\text{Var}(X) = p - p^2 = p(1-p)$.

### Worked Example

A machine produces a defective part with probability $p=0.03$.
Inspect one part: $X=1$ if defective, $X=0$ if good.

$$E[X] = 0.03, \quad \text{Var}(X) = 0.03 \times 0.97 = 0.0291$$

Now inspect $n=100$ parts independently. Let $S = X_1 + \cdots + X_{100}$.
$S$ counts total defectives and $S \sim \text{Binomial}(100, 0.03)$.

$$E[S] = 100 \times 0.03 = 3, \quad \text{Var}(S) = 100 \times 0.0291 = 2.91$$

## Key Properties

- $E[X] = p$: mean equals the success probability
- $\text{Var}(X) = pq$: maximized at $p=0.5$, equals 0 at $p=0$ or $p=1$
- Bernoulli$(p)$ = Binomial$(1, p)$

## Exam Gotchas

- $\text{Var}(X) = pq$, not $p$ or $p^2$. The exam sometimes gives $E[X]$ and asks
  for $\text{Var}(X)$ — you need $p(1-p)$, not $p$.
- When $n$ independent Bernoulli$(p)$ trials are summed, the result is
  Binomial$(n, p)$ — this connection is fundamental."""

THEORY["uv.binomial"] = r"""## Why This Exists

Count the number of successes in $n$ independent trials. This is the most common
discrete distribution on Exam P because it naturally models a fixed number of
repeated, independent yes/no experiments.

## Intuition

Flip 10 fair coins. How many heads? Each flip is Bernoulli$(0.5)$, and we're
summing 10 of them. The result is Binomial$(10, 0.5)$.

Key condition: fixed $n$, each trial independent, same $p$ each time.

## The Formulas

$X \sim \text{Bin}(n, p)$:

$$P(X=k) = \binom{n}{k}p^k(1-p)^{n-k}, \quad k = 0, 1, \ldots, n$$

$$E[X] = np, \qquad \text{Var}(X) = np(1-p)$$

**Tail probabilities:**

$$P(X \geq k) = 1 - P(X \leq k-1) = 1 - \sum_{j=0}^{k-1}\binom{n}{j}p^j(1-p)^{n-j}$$

### Worked Example

A multiple-choice test has 5 questions, each with 4 options. You guess randomly.
Let $X$ = number correct. $X \sim \text{Bin}(5, 0.25)$.

$$P(X \geq 3) = P(X=3) + P(X=4) + P(X=5)$$

$$P(X=3) = \binom{5}{3}(0.25)^3(0.75)^2 = 10 \times 0.015625 \times 0.5625 = 0.0879$$

$$P(X=4) = \binom{5}{4}(0.25)^4(0.75)^1 = 5 \times 0.00391 \times 0.75 = 0.0146$$

$$P(X=5) = (0.25)^5 = 0.00098$$

$$P(X \geq 3) \approx 0.1035$$

## Key Properties

| | Value |
|---|---|
| Support | $\{0, 1, \ldots, n\}$ |
| Mean | $np$ |
| Variance | $np(1-p)$ |
| Special case | $n=1$: Bernoulli$(p)$ |

## Exam Gotchas

- "Without replacement" → Hypergeometric, not Binomial. Binomial requires
  independence between trials.
- $P(X \geq k) \neq 1 - P(X \leq k)$. Be careful: $P(X \geq k) = 1 - P(X \leq k-1)$.
- For large $n$, small $p$ with $np$ moderate, you can approximate Binomial by
  Poisson($\lambda = np$)."""

THEORY["uv.geometric"] = r"""## Why This Exists

The Geometric distribution counts how many trials you need until the first success.
It arises naturally in reliability (first failure), quality control (first defect
found), and sequential testing.

## Intuition

You keep flipping a coin until you get heads. The number of flips needed is
Geometric. Each flip is a fresh Bernoulli trial — previous failures don't make
the next success more likely. This is the **memoryless property**.

## The Formulas

$X \sim \text{Geometric}(p)$ (number of **trials** until first success):

$$P(X = k) = (1-p)^{k-1}\,p, \quad k = 1, 2, 3, \ldots$$

$$P(X \leq k) = 1 - (1-p)^k, \qquad P(X \geq k) = (1-p)^{k-1}$$

$$E[X] = \frac{1}{p}, \qquad \text{Var}(X) = \frac{1-p}{p^2}$$

**Memoryless property:**

$$P(X > m+n \mid X > m) = P(X > n)$$

### Worked Example

A machine fails on any given day with probability $p = 0.1$.
Let $X$ = day of first failure. $X \sim \text{Geometric}(0.1)$.

$$E[X] = \frac{1}{0.1} = 10 \text{ days}$$

$$P(X > 5) = (1-0.1)^5 = 0.9^5 = 0.5905$$

Memoryless: given the machine survived 5 days, the expected remaining time
until failure is still $E[X] = 10$ days. The past 5 days are irrelevant.

## Exam Gotchas

- Support starts at 1, not 0. You always need at least one trial.
- **Two conventions exist**: some textbooks define $X$ = number of **failures**
  before the first success (support $\{0, 1, 2, \ldots\}$). The exam and this
  system use $X$ = number of **trials** (support $\{1, 2, 3, \ldots\}$). Confirm
  which is being used.
- Geometric is the **only** discrete memoryless distribution."""

THEORY["uv.negbinomial"] = r"""## Why This Exists

The Negative Binomial extends the Geometric to wait for the $r$-th success
(not just the first). It appears in insurance (number of claims until $r$
large losses), reliability ($r$-th component failure), and queuing.

## Intuition

You need $r$ successes. After each success you keep going until the next one.
Each "leg" of the journey is Geometric — you wait Geometric$(p)$ trials for
each success. The total is the sum of $r$ independent Geometric$(p)$ variables.

## The Formulas

$X$ = number of **trials** until the $r$-th success:

$$P(X=k) = \binom{k-1}{r-1}p^r(1-p)^{k-r}, \quad k = r, r+1, r+2, \ldots$$

$$E[X] = \frac{r}{p}, \qquad \text{Var}(X) = \frac{r(1-p)}{p^2}$$

**Why $\binom{k-1}{r-1}$?** Of the $k$ trials, the last one must be a success.
The remaining $k-1$ trials contain exactly $r-1$ successes — choose which ones.

### Worked Example

A company interviews candidates until it hires $r=3$ people. Each interview
succeeds with $p = 0.4$. Let $X$ = total interviews conducted.

$$E[X] = \frac{3}{0.4} = 7.5 \text{ interviews}$$

$$\text{Var}(X) = \frac{3 \times 0.6}{0.16} = 11.25$$

$$P(X=5) = \binom{4}{2}(0.4)^3(0.6)^2 = 6 \times 0.064 \times 0.36 = 0.1382$$

## Exam Gotchas

- The last trial is always the $r$-th success — don't double-count it in the
  binomial coefficient. The $\binom{k-1}{r-1}$ counts the first $k-1$ positions.
- Special case $r=1$: Negative Binomial$(1, p)$ = Geometric$(p)$.
- Formulas for "failures before $r$-th success" (support starting at 0) differ;
  the mean becomes $r(1-p)/p$ in that convention."""

THEORY["uv.hypergeometric"] = r"""## Why This Exists

The Hypergeometric models sampling **without replacement** from a finite population.
Binomial assumes independence; without replacement the trials are dependent, and
Hypergeometric handles this correctly.

## Intuition

A box has 10 balls: 4 red, 6 blue. Draw 3 without replacing. The colors of the
draws are not independent — after drawing red balls, fewer red balls remain.
The Hypergeometric gives the exact probability of getting exactly $k$ red.

## The Formulas

Population $N$, of which $K$ are successes. Draw $n$ **without replacement**.
$X$ = number of successes in the draw.

$$P(X=k) = \frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}, \quad \max(0, n-(N-K)) \leq k \leq \min(n,K)$$

$$E[X] = n\frac{K}{N}, \qquad \text{Var}(X) = n\frac{K}{N}\cdot\frac{N-K}{N}\cdot\frac{N-n}{N-1}$$

The factor $\dfrac{N-n}{N-1}$ is the **finite-population correction** — variance is
smaller than Binomial because drawing without replacement reduces variability.

### Worked Example

Auditors check 5 files from a batch of 20 (3 contain errors).
$N=20$, $K=3$, $n=5$. Find $P(X=1)$.

$$P(X=1) = \frac{\binom{3}{1}\binom{17}{4}}{\binom{20}{5}} = \frac{3 \times 2380}{15504} = \frac{7140}{15504} \approx 0.4606$$

## Exam Gotchas

- **The cue is "without replacement" from a finite population.** The Binomial
  would be wrong here because trials are dependent.
- The mean $nK/N$ is identical to the Binomial mean with $p = K/N$. The
  variance differs due to the finite-population correction.
- If the population is very large relative to the sample, the correction
  $\approx 1$ and Hypergeometric $\approx$ Binomial."""

THEORY["uv.poisson"] = r"""## Why This Exists

The Poisson distribution counts events occurring randomly over time or space
at a constant average rate. It's the go-to model for insurance claim counts,
server requests, radioactive decay, and any "how many events in a fixed interval"
question.

## Intuition

Events arrive at a constant rate $\lambda$ per unit time (or area, volume, etc.).
The number of arrivals in one unit of time follows Poisson$(\lambda)$. Key feature:
events are rare and independent — the arrival of one event doesn't trigger or
prevent another.

## The Formulas

$X \sim \text{Pois}(\lambda)$:

$$P(X=k) = \frac{e^{-\lambda}\lambda^k}{k!}, \quad k = 0, 1, 2, \ldots$$

$$E[X] = \lambda, \qquad \text{Var}(X) = \lambda$$

**Mean equals variance** — the defining signature of Poisson.

**MGF:** $M(t) = e^{\lambda(e^t - 1)}$

**Additive property:** if $X \sim \text{Pois}(\lambda_1)$ and $Y \sim \text{Pois}(\lambda_2)$
independently, then $X+Y \sim \text{Pois}(\lambda_1+\lambda_2)$.

### Worked Example

A call center receives an average of 3 calls per minute. $X \sim \text{Pois}(3)$.

$$P(X=0) = e^{-3} \approx 0.0498 \quad \text{(no calls this minute)}$$

$$P(X \geq 1) = 1 - P(X=0) = 1 - e^{-3} \approx 0.9502$$

$$P(X=2) = \frac{e^{-3}\cdot 3^2}{2!} = \frac{0.0498 \times 9}{2} \approx 0.2240$$

## Exam Gotchas

- **Mean = Variance = $\lambda$**: if a problem states mean and variance are equal,
  Poisson is the likely model.
- $P(X \geq 1) = 1 - e^{-\lambda}$ — memorize this. "At least one event" is extremely
  common on the exam.
- Poisson is the limit of Binomial$(n,p)$ as $n \to \infty$, $p \to 0$, $np = \lambda$ fixed."""

THEORY["uv.discrete_uniform"] = r"""## Why This Exists

The discrete uniform distribution models situations where every outcome in a
finite set is equally likely — rolling a fair die, drawing a card from a shuffled
deck, or picking a random integer from a range.

## Intuition

Roll a fair die. Each of the 6 faces shows up with probability 1/6. No outcome
is preferred. The distribution is perfectly flat — "uniform" — over $\{1,2,3,4,5,6\}$.

## The Formulas

$X \sim \text{DiscreteUniform}(1, n)$:

$$P(X=k) = \frac{1}{n}, \quad k = 1, 2, \ldots, n$$

$$E[X] = \frac{n+1}{2}, \qquad \text{Var}(X) = \frac{n^2-1}{12}$$

**Derivation of the mean:** average of $1$ through $n$ is $(1+n)/2$ — the midpoint.

**General support $\{a, a+1, \ldots, b\}$:**

$$E[X] = \frac{a+b}{2}, \qquad \text{Var}(X) = \frac{(b-a)(b-a+2)}{12}$$

### Worked Example

Roll a fair 6-sided die. $X \sim \text{DiscreteUniform}(1,6)$.

$$E[X] = \frac{6+1}{2} = 3.5, \qquad \text{Var}(X) = \frac{36-1}{12} = \frac{35}{12} \approx 2.917$$

$$P(X = 4) = \frac{1}{6} \approx 0.1667$$

## Exam Gotchas

- The formula $\text{Var}(X) = (n^2-1)/12$ applies when support is $\{1,\ldots,n\}$.
  For a general range, use the general formula.
- Don't confuse with Continuous Uniform. Discrete: finitely many values, PMF at
  points. Continuous: intervals, use PDF."""

THEORY["uv.continuous_uniform"] = r"""## Why This Exists

The Continuous Uniform distribution is the simplest continuous distribution:
every value in an interval is equally likely. It's the starting point for
many simulations and models where you have no reason to prefer one value over another.

## Intuition

Buses arrive every 10 minutes. You arrive at a random time. Your waiting time
$X \sim U(0, 10)$ — any wait from 0 to 10 minutes is equally likely. The density
is flat (constant) over $[0, 10]$.

## The Formulas

$X \sim U(a, b)$:

$$f(x) = \frac{1}{b-a}, \quad x \in (a, b)$$

$$F(x) = \frac{x-a}{b-a}, \quad x \in [a,b]$$

$$E[X] = \frac{a+b}{2}, \qquad \text{Var}(X) = \frac{(b-a)^2}{12}$$

**Probability of any sub-interval:**

$$P(c < X < d) = \frac{d-c}{b-a} \quad \text{(fraction of the total width)}$$

### Worked Example

$X \sim U(2, 8)$. Find $P(3 < X < 6)$ and the median.

$$P(3 < X < 6) = \frac{6-3}{8-2} = \frac{3}{6} = 0.5$$

Median: solve $F(m) = 0.5 \Rightarrow (m-2)/6 = 0.5 \Rightarrow m = 5$.
(The median always equals the mean for a symmetric distribution.)

## Exam Gotchas

- $\text{Var}(X) = (b-a)^2/12$ — the width is **squared** in the numerator.
- "$X$ is equally likely to take any value in $[a,b]$" → Uniform$(a,b)$.
- Useful identity: $X \sim U(a,b)$ implies $Y = (X-a)/(b-a) \sim U(0,1)$."""

THEORY["uv.exponential"] = r"""## Why This Exists

The Exponential distribution models the time until the first event in a Poisson
process — waiting time until the next customer arrives, time until a component
fails, time until the next earthquake. It is the single most tested continuous
distribution on Exam P.

## Intuition

If events arrive at rate $\lambda$ per unit time (Poisson process), the time
between consecutive events follows Exponential$(\lambda)$. The key property:
**memoryless**. A component that has survived 100 hours has the same remaining
lifetime distribution as a brand-new component.

## The Formulas

$X \sim \text{Exp}(\lambda)$ (rate parameterization):

$$f(x) = \lambda e^{-\lambda x}, \quad x > 0$$

$$F(x) = 1 - e^{-\lambda x}, \qquad S(x) = P(X > x) = e^{-\lambda x}$$

$$E[X] = \frac{1}{\lambda}, \qquad \text{Var}(X) = \frac{1}{\lambda^2}$$

**Memoryless property:**

$$P(X > s + t \mid X > s) = P(X > t) = e^{-\lambda t}$$

**Percentile:** $x_p = -\ln(1-p)/\lambda$

**Median:** $m = \ln(2)/\lambda \approx 0.693/\lambda$ (less than the mean $1/\lambda$).

### Worked Example

Machine lifetimes follow Exp$(\lambda = 0.2)$ (mean life = 5 years).

$P(\text{survives 3 years}) = e^{-0.2 \times 3} = e^{-0.6} \approx 0.5488$

Given it's survived 3 years, $P(\text{survives 5 more}) = e^{-0.2 \times 5} = e^{-1} \approx 0.368$
(same as $P(X > 5)$ for a brand-new machine — memoryless).

90th percentile: $x_{0.9} = -\ln(0.1)/0.2 = \ln(10)/0.2 \approx 11.5$ years.

## Exam Gotchas

- $E[X] = 1/\lambda$ — the mean is the **reciprocal** of the rate. If $\lambda = 2$,
  the mean is 0.5, not 2.
- Memoryless is unique to the Exponential among continuous distributions.
- The Exponential is Gamma$(\alpha=1, \theta)$ with $\theta = 1/\lambda$."""

THEORY["uv.gamma"] = r"""## Why This Exists

The Gamma distribution generalizes the Exponential to the waiting time until
the $r$-th event in a Poisson process. It also appears in Bayesian statistics,
reliability, and as the parent of the chi-square distribution.

## Intuition

If events arrive at rate $1/\theta$ per unit time, the time until the **first**
event is Exp$(1/\theta)$ = Gamma$(1, \theta)$. The time until the **$r$-th** event
is Gamma$(\alpha, \theta)$ with integer $\alpha = r$ — it's the sum of $r$ iid
Exponentials, each with mean $\theta$.

## The Formulas

$X \sim \text{Gamma}(\alpha, \theta)$ (SOA convention: shape $\alpha$, scale $\theta$):

$$f(x) = \frac{x^{\alpha-1}e^{-x/\theta}}{\theta^\alpha\,\Gamma(\alpha)}, \quad x > 0$$

$$E[X] = \alpha\theta, \qquad \text{Var}(X) = \alpha\theta^2$$

**MGF:** $M(t) = (1 - \theta t)^{-\alpha}$, valid for $t < 1/\theta$

**Additive property:** if $X_i \sim \text{Gamma}(\alpha_i, \theta)$ independently
(same $\theta$!), then $\sum X_i \sim \text{Gamma}(\sum \alpha_i, \theta)$.

**Special cases:**

| Parameters | Distribution |
|---|---|
| $\alpha = 1$ | Exponential, mean $\theta$ |
| Integer $\alpha = r$ | Sum of $r$ iid Exp$(1/\theta)$ |
| $\alpha = k/2$, $\theta = 2$ | $\chi^2$ with $k$ degrees of freedom |

### Worked Example

System has 3 backup components, each lasting Exp$(1/4)$ (mean 4 hours) independently.
Total system life $X \sim \text{Gamma}(3, 4)$.

$$E[X] = 3 \times 4 = 12 \text{ hours}, \qquad \text{Var}(X) = 3 \times 16 = 48$$

If instead components had different rates, the total is NOT Gamma — use MGF.

## Exam Gotchas

- SOA uses scale $\theta$ (mean = $\alpha\theta$). Some texts use rate $\beta = 1/\theta$
  (mean = $\alpha/\beta$). Double-check the parameterization.
- The additive property requires the **same scale** $\theta$. Different scales don't add.
- The Gamma function: $\Gamma(n) = (n-1)!$ for positive integers, $\Gamma(1/2) = \sqrt{\pi}$."""

THEORY["uv.normal"] = r"""## Why This Exists

The Normal distribution is the most important distribution in statistics. By the
Central Limit Theorem, sums of many independent random variables are approximately
normal — so averages, totals, and measurement errors all tend toward Normal.

## Intuition

Bell-shaped, symmetric around the mean. 68% of values fall within 1 standard
deviation of the mean, 95% within 2, 99.7% within 3. The mean, median, and
mode all coincide.

## The Formulas

$X \sim N(\mu, \sigma^2)$:

**Standardization:**

$$Z = \frac{X - \mu}{\sigma} \sim N(0, 1)$$

**Computing probabilities:**

$$P(a < X < b) = \Phi\!\left(\frac{b-\mu}{\sigma}\right) - \Phi\!\left(\frac{a-\mu}{\sigma}\right)$$

where $\Phi(z) = P(Z \leq z)$ is the standard normal CDF (from the SOA table).

**MGF:** $M(t) = e^{\mu t + \sigma^2 t^2 / 2}$

**Linear transforms:**

$$aX + b \sim N(a\mu + b,\, a^2\sigma^2)$$

**Sum of independents:**

$$X_1 + X_2 \sim N(\mu_1 + \mu_2,\; \sigma_1^2 + \sigma_2^2)$$

### Worked Example

$X \sim N(100, 225)$ (so $\mu=100$, $\sigma=15$). Find $P(85 < X < 130)$.

Standardize the endpoints:

$$z_1 = \frac{85-100}{15} = -1, \qquad z_2 = \frac{130-100}{15} = 2$$

$$P(85 < X < 130) = \Phi(2) - \Phi(-1) = \Phi(2) - (1-\Phi(1))$$

$$= 0.9772 - (1 - 0.8413) = 0.9772 - 0.1587 = 0.8185$$

## Exam Gotchas

- For negative $z$: $\Phi(-z) = 1 - \Phi(z)$. Tables give only $z \geq 0$.
- $P(X > x) = 1 - \Phi\!\left(\frac{x-\mu}{\sigma}\right)$.
- Normal distribution is fully specified by its mean and variance only."""

THEORY["uv.beta"] = r"""## Why This Exists

The Beta distribution lives on $(0,1)$ and models probabilities, proportions,
and rates. Its flexible shape (controlled by two parameters) can be uniform, U-shaped,
J-shaped, or bell-shaped — making it a powerful model for bounded quantities.

## Intuition

Beta$(\alpha, \beta)$ arises naturally as the distribution of order statistics of
Uniform$(0,1)$ samples, and as the conjugate prior for Binomial probabilities in
Bayesian inference. On Exam P, it appears less often — focus on the mean formula.

## The Formulas

$X \sim \text{Beta}(\alpha, \beta)$, $x \in (0,1)$:

$$f(x) = \frac{x^{\alpha-1}(1-x)^{\beta-1}}{B(\alpha, \beta)}$$

where $B(\alpha,\beta) = \dfrac{\Gamma(\alpha)\Gamma(\beta)}{\Gamma(\alpha+\beta)}$

$$E[X] = \frac{\alpha}{\alpha+\beta}, \qquad \text{Var}(X) = \frac{\alpha\beta}{(\alpha+\beta)^2(\alpha+\beta+1)}$$

**Special cases:**
- $\alpha = \beta = 1$: Uniform$(0,1)$ — flat density
- $\alpha = \beta$: symmetric, mean $= 0.5$
- $\alpha < 1$ and $\beta < 1$: U-shaped (bimodal at 0 and 1)
- $\alpha > 1$ and $\beta > 1$: single-peaked (bell-shaped)

### Worked Example

$X \sim \text{Beta}(2, 5)$. Find the mean and verify it makes sense.

$$E[X] = \frac{2}{2+5} = \frac{2}{7} \approx 0.286$$

The shape is skewed right toward 0 (since $\beta > \alpha$), so the mean below
0.5 makes sense.

## Exam Gotchas

- The mean formula $\alpha/(\alpha+\beta)$ is what the exam tests. Variance
  is rarely computed from scratch.
- The density integrates to 1 by construction (that's the purpose of $B(\alpha,\beta)$
  in the denominator) — don't need to normalize."""

THEORY["uv.lognormal"] = r"""## Why This Exists

The Lognormal models a quantity whose logarithm is normally distributed.
Insurance loss amounts, stock prices, and incomes are often modeled as lognormal
because they're positive and right-skewed.

## Intuition

If $Y = e^X$ where $X \sim N(\mu, \sigma^2)$, then $Y$ is lognormal. Equivalently,
$\ln Y \sim N(\mu, \sigma^2)$. Multiplying many independent positive factors
(like percentage growth rates) produces a lognormal quantity — by the same logic
that sums produce normals.

## The Formulas

$Y$ is lognormal if $\ln Y \sim N(\mu, \sigma^2)$:

$$E[Y] = e^{\mu + \sigma^2/2}$$

$$\text{Var}(Y) = \left(e^{\sigma^2} - 1\right)e^{2\mu + \sigma^2}$$

**Computing probabilities** — convert to Normal:

$$P(Y \leq y) = P\!\left(\ln Y \leq \ln y\right) = \Phi\!\left(\frac{\ln y - \mu}{\sigma}\right)$$

### Worked Example

Annual losses $Y$ are lognormal with $\ln Y \sim N(7, 0.25)$ (so $\mu=7$, $\sigma=0.5$).

$$E[Y] = e^{7 + 0.25/2} = e^{7.125} \approx 1{,}250$$

$$P(Y > 2{,}000) = P\!\left(Z > \frac{\ln 2000 - 7}{0.5}\right) = P\!\left(Z > \frac{7.601 - 7}{0.5}\right) = P(Z > 1.20)$$

$$= 1 - \Phi(1.20) = 1 - 0.8849 = 0.1151$$

## Exam Gotchas

- $\mu$ and $\sigma^2$ are the parameters of the **underlying Normal** ($\ln Y$),
  not the mean and variance of $Y$ itself.
- $E[Y] = e^\mu \cdot e^{\sigma^2/2}$: the factor $e^{\sigma^2/2} > 1$ always makes
  the mean larger than $e^\mu$.
- To find probabilities: **take logarithm of the event's threshold**, then use $\Phi$."""

THEORY["uv.chisquare"] = r"""## Why This Exists

The Chi-square distribution arises when you square and sum standard normal variables.
It's fundamental in statistical testing (goodness-of-fit, independence tests) and
appears on Exam P as a special case of the Gamma distribution.

## Intuition

If $Z_1, Z_2, \ldots, Z_k$ are iid $N(0,1)$, then $X = Z_1^2 + Z_2^2 + \cdots + Z_k^2$
follows $\chi^2(k)$. The $k$ "degrees of freedom" count how many squared normals
are summed. Larger $k$ → heavier right tail → larger mean and variance.

## The Formulas

$X \sim \chi^2(k)$:

This is Gamma$(\alpha = k/2,\; \theta = 2)$.

$$E[X] = k, \qquad \text{Var}(X) = 2k$$

**Additive property:**

$$\chi^2(m) + \chi^2(n) \stackrel{\text{indep}}{=} \chi^2(m+n)$$

(Same-scale Gamma addition.)

### Worked Example

$X \sim \chi^2(4)$ (which is Gamma$(2, 2)$).

$$E[X] = 4, \qquad \text{Var}(X) = 8$$

This is also the sum of 4 squared standard normals, or equivalently, the sum
of 2 independent Exp$(1/2)$ random variables.

## Key Properties

| $k$ (degrees of freedom) | Mean | Variance |
|---|---|---|
| 1 | 1 | 2 |
| 4 | 4 | 8 |
| 10 | 10 | 20 |

## Exam Gotchas

- Mean $= k$, Variance $= 2k$. Students often write Var $= k$ by analogy with
  Poisson (where mean = variance). For chi-square, Var $= 2k$.
- $\chi^2(2) = \text{Exp}(1/2)$ — a useful special case.
- On Exam P, chi-square appears mainly in MGF problems and distribution identification."""

THEORY["uv.pareto"] = r"""## Why This Exists

The Pareto distribution models "heavy-tailed" phenomena where large values are
far more common than a Normal or Exponential would predict — wealth distribution,
insurance losses, natural disasters. It decays polynomially, not exponentially.

## Intuition

Exponential losses are "light-tailed": a very large loss is vanishingly unlikely.
Pareto losses are "heavy-tailed": large losses are much more common. This matters
enormously for insurance: the few largest claims dominate total loss.

## The Formulas

$X \sim \text{Pareto}(\alpha, \theta)$ (SOA parameterization):

$$f(x) = \frac{\alpha\theta^\alpha}{(x+\theta)^{\alpha+1}}, \quad x > 0$$

$$S(x) = P(X > x) = \left(\frac{\theta}{x+\theta}\right)^\alpha$$

$$E[X] = \frac{\theta}{\alpha - 1} \quad (\alpha > 1)$$

$$\text{Var}(X) = \frac{\alpha\theta^2}{(\alpha-1)^2(\alpha-2)} \quad (\alpha > 2)$$

**Moments require $\alpha$ large enough:**

| Moment | Requires |
|---|---|
| $E[X]$ exists | $\alpha > 1$ |
| $\text{Var}(X)$ exists | $\alpha > 2$ |

### Worked Example

$X \sim \text{Pareto}(\alpha=3, \theta=2)$.

$$E[X] = \frac{2}{3-1} = 1, \qquad \text{Var}(X) = \frac{3 \times 4}{(2)^2(1)} = 3$$

$$P(X > 5) = \left(\frac{2}{5+2}\right)^3 = \left(\frac{2}{7}\right)^3 = \frac{8}{343} \approx 0.023$$

## Exam Gotchas

- Use $S(x) = (\theta/(x+\theta))^\alpha$ directly — don't integrate the PDF.
- Mean doesn't exist when $\alpha \leq 1$; variance doesn't exist when $\alpha \leq 2$.
- SOA Pareto has $(x+\theta)$ in the denominator — some texts use $x/\theta$ instead.
  Know the SOA form."""

THEORY["uv.weibull"] = r"""## Why This Exists

The Weibull distribution generalizes the Exponential for survival analysis and
reliability engineering. Its hazard rate can increase, decrease, or stay constant
— making it more flexible than the memoryless Exponential.

## Intuition

Light bulbs fail more often as they age (increasing hazard). Infant mortality
has high early failure rate that decreases (decreasing hazard). The Exponential
has constant hazard. Weibull handles all three through its shape parameter $\alpha$.

## The Formulas

$X \sim \text{Weibull}(\alpha, \theta)$ (SOA parameterization):

$$F(x) = 1 - e^{-(x/\theta)^\alpha}, \quad x > 0$$

$$S(x) = P(X > x) = e^{-(x/\theta)^\alpha}$$

$$E[X] = \theta\,\Gamma\!\left(1 + \frac{1}{\alpha}\right)$$

**Hazard rate:** $h(x) = f(x)/S(x) = \frac{\alpha}{\theta}\left(\frac{x}{\theta}\right)^{\alpha-1}$

| $\alpha$ | Hazard | Interpretation |
|---|---|---|
| $< 1$ | Decreasing | Infant mortality (early burn-in) |
| $= 1$ | Constant | Memoryless (reduces to Exponential) |
| $> 1$ | Increasing | Wear-out (aging components) |

### Worked Example

$X \sim \text{Weibull}(\alpha=2, \theta=10)$.

$$P(X > 8) = e^{-(8/10)^2} = e^{-0.64} \approx 0.5273$$

$$E[X] = 10\,\Gamma(1 + 0.5) = 10\,\Gamma(1.5) = 10 \times 0.5\sqrt{\pi} \approx 8.862$$

## Exam Gotchas

- Use $S(x) = e^{-(x/\theta)^\alpha}$ for survival probabilities — no integration needed.
- $\alpha=1$ gives Exponential with mean $\theta$ (confirm: $\Gamma(2)=1$, so $E[X]=\theta$).
- $E[X]$ requires knowing Gamma function values: $\Gamma(3/2) = \sqrt{\pi}/2$,
  $\Gamma(2) = 1$, $\Gamma(5/2) = 3\sqrt{\pi}/4$."""

# ── Multivariate Distributions ────────────────────────────────────────────────

THEORY["mv.joint"] = r"""## Why This Exists

Real problems involve multiple random variables simultaneously — losses from two
lines of insurance, heights and weights of individuals, lifetime of two paired
components. The joint distribution captures how they co-vary.

## Intuition

A single random variable has a 1D distribution spread over a line. Two random
variables have a 2D distribution spread over a plane. The joint PDF $f(x,y)$
describes the "density" of probability at each point $(x,y)$ in the plane.

## The Formulas

**Joint PDF (continuous):** $f(x,y) \geq 0$, $\int\!\!\int f(x,y)\,dx\,dy = 1$

**Probability over a region $R$:**

$$P((X,Y) \in R) = \int\!\!\int_R f(x,y)\,dx\,dy$$

**Finding a normalizing constant:** set the double integral over the entire
support equal to 1 and solve for $c$.

### Worked Example

$f(x,y) = cxy$ for $0 < x < 1$, $0 < y < 1$. Find $c$.

$$\int_0^1\!\int_0^1 cxy\,dx\,dy = c\int_0^1 y\,dy \cdot \int_0^1 x\,dx = c \cdot \frac{1}{2} \cdot \frac{1}{2} = \frac{c}{4} = 1 \implies c = 4$$

Find $P(X < 0.5, Y < 0.5)$:

$$\int_0^{0.5}\!\int_0^{0.5} 4xy\,dx\,dy = 4 \cdot \frac{(0.5)^2}{2} \cdot \frac{(0.5)^2}{2} = 4 \times 0.0625 = 0.0625$$

## Key Properties

- Always integrate over **both** variables to normalize.
- The integration order can be swapped (Fubini's theorem) when limits are constants.
- For non-rectangular supports (triangles, wedges), limits of the inner integral
  depend on the outer variable.

## Exam Gotchas

- **Draw the support region first.** Triangular region ($0 < x < y < 1$) has
  non-constant limits and is the single most common source of integration errors.
- For a rectangular support with factored density $f(x,y) = g(x)h(y)$: $X$ and
  $Y$ are independent (see next concept)."""

THEORY["mv.marginal"] = r"""## Why This Exists

Given the joint distribution of $(X,Y)$, you often want the distribution of $X$
alone — ignoring $Y$. The marginal distribution answers this.

## Intuition

Imagine a 2D probability density spread over the $xy$-plane. To find the marginal
density of $X$, collapse the 2D surface down onto the $x$-axis by integrating out
$y$ — summing all the probability above each $x$ value.

## The Formulas

**Marginal PDFs:**

$$f_X(x) = \int_{-\infty}^{\infty} f(x,y)\,dy, \qquad f_Y(y) = \int_{-\infty}^{\infty} f(x,y)\,dx$$

For discrete: replace integrals with sums over the other variable.

**The integration limits matter.** On a triangular support $0 < x < y < 1$:

$$f_X(x) = \int_x^1 f(x,y)\,dy \quad \text{(the lower limit depends on } x\text{!)}$$

### Worked Example

$f(x,y) = 4xy$ for $0 < x < 1$, $0 < y < 1$ (rectangular support — limits don't depend on each other).

$$f_X(x) = \int_0^1 4xy\,dy = 4x \cdot \frac{y^2}{2}\Big|_0^1 = 2x, \quad 0 < x < 1$$

$$f_Y(y) = \int_0^1 4xy\,dx = 4y \cdot \frac{x^2}{2}\Big|_0^1 = 2y, \quad 0 < y < 1$$

Check: $f(x,y) = 2x \cdot 2y = f_X(x)\cdot f_Y(y)$ — yes, they're independent.

## Exam Gotchas

- After computing a marginal, verify $\int f_X(x)\,dx = 1$ as a sanity check.
- For triangular support $0 < x < y < 1$: $f_X(x) = \int_x^1 \cdots dy$ and
  $f_Y(y) = \int_0^y \cdots dx$. The limits come from the support, not $\pm\infty$."""

THEORY["mv.conditional_dist"] = r"""## Why This Exists

Given that $X$ takes a specific value, what does the distribution of $Y$ look like?
The conditional distribution answers this — it's the joint distribution "sliced"
at a fixed $x$ and re-normalized to sum to 1.

## Intuition

Think of the joint PDF as a landscape of hills. Fix $X = x$: you're now standing
on a particular line. The conditional density $f_{Y|X}(y|x)$ is the profile of
the landscape along that line, rescaled so it integrates to 1.

## The Formulas

$$f_{Y|X}(y|x) = \frac{f(x,y)}{f_X(x)}, \quad f_X(x) > 0$$

**Recipe:**
1. Find $f(x,y)$.
2. Compute marginal $f_X(x) = \int f(x,y)\,dy$.
3. Divide: $f_{Y|X}(y|x) = f(x,y)/f_X(x)$.
4. Identify the support of $y$ for the given fixed $x$.

### Worked Example

$f(x,y) = \frac{3}{2}(x^2 + y^2)$ for $0 < x < 1$, $0 < y < 1$.

Step 1 — marginal:

$$f_X(x) = \int_0^1 \frac{3}{2}(x^2+y^2)\,dy = \frac{3}{2}\left[x^2 y + \frac{y^3}{3}\right]_0^1 = \frac{3}{2}\left(x^2 + \frac{1}{3}\right)$$

Step 2 — conditional:

$$f_{Y|X}(y|x) = \frac{\frac{3}{2}(x^2+y^2)}{\frac{3}{2}(x^2+\frac{1}{3})} = \frac{x^2+y^2}{x^2+\frac{1}{3}}, \quad 0 < y < 1$$

## Exam Gotchas

- The conditional density is a function of $y$ — treat $x$ as a **fixed constant**.
- Check that $\int f_{Y|X}(y|x)\,dy = 1$ over the conditional support.
- The conditional support of $y$ may depend on the fixed $x$ (especially on
  triangular supports)."""

THEORY["mv.independence_rv"] = r"""## Why This Exists

Two random variables are independent if knowing the value of one tells you nothing
about the other. This is the most useful simplifying assumption in probability —
it lets you factor joint densities and multiply probabilities.

## Intuition

$X$ and $Y$ are independent if the joint density factors into a product:
$f(x,y) = f_X(x) \cdot f_Y(y)$. Visually: the 2D density surface is a product
of two 1D curves — like a mountain range vs. a cross-section times a cross-section.

## The Test (Both Conditions Must Hold)

**1. Factorization:** $f(x,y) = g(x) \cdot h(y)$ for some functions $g$ and $h$.

**2. Rectangular support:** The range of $y$ does not depend on $x$, and vice versa.

If either condition fails, $X$ and $Y$ are dependent.

### Worked Example

**Example 1 (independent):** $f(x,y) = 4xy$, $0 < x < 1$, $0 < y < 1$.
Factored: $g(x) = 2x$, $h(y) = 2y$. Rectangular support. **Independent.**

**Example 2 (dependent):** $f(x,y) = 2$ for $0 < x < y < 1$.
The support is a triangle — the range of $x$ is $(0, y)$, which depends on $y$.
**Dependent** even though the density formula is a constant.

**Example 3 (dependent):** $f(x,y) = e^{-x-y}$, $0 < x < 1$, $0 < y < \infty$.
This factors as $e^{-x} \cdot e^{-y}$, BUT the support is not rectangular
(x is bounded by 1 while y is not). So check: yes, the bounds of $x$ don't depend
on $y$, so this IS independent. The marginal of $x$ is truncated Exponential.

## Exam Gotchas

- Triangular support ($0 < x < y$) **always** means dependent.
- $\text{Cov}(X,Y) = 0$ does not imply independence. But independent $\Rightarrow$
  $\text{Cov} = 0$ and $E[XY] = E[X]E[Y]$."""

THEORY["mv.covariance"] = r"""## Why This Exists

Covariance measures how two random variables move together. Positive covariance:
when $X$ is above its mean, $Y$ tends to be above its mean too. Negative covariance:
they move in opposite directions. This affects the variance of their sum.

## Intuition

Cov$(X,Y) = E[(X-\mu_X)(Y-\mu_Y)]$. The product $(X-\mu_X)(Y-\mu_Y)$ is positive
when both deviations have the same sign and negative when they differ. On average,
positive Cov means they co-vary in the same direction.

## The Formulas

**Shortcut (always use this):**

$$\text{Cov}(X,Y) = E[XY] - E[X]\,E[Y]$$

**Computing $E[XY]$:**

$$E[XY] = \int\!\!\int xy\,f(x,y)\,dx\,dy$$

**Variance of a sum:**

$$\text{Var}(X+Y) = \text{Var}(X) + \text{Var}(Y) + 2\,\text{Cov}(X,Y)$$

$$\text{Var}(X-Y) = \text{Var}(X) + \text{Var}(Y) - 2\,\text{Cov}(X,Y)$$

**Properties:**

$$\text{Cov}(X,X) = \text{Var}(X), \qquad \text{Cov}(aX+b,\, cY+d) = ac\,\text{Cov}(X,Y)$$

### Worked Example

$f(x,y) = \frac{3}{2}(x^2+y^2)$ for $0<x<1$, $0<y<1$.

Find Cov$(X,Y)$.

First compute $E[XY]$:

$$E[XY] = \int_0^1\!\int_0^1 xy \cdot \frac{3}{2}(x^2+y^2)\,dx\,dy = \frac{3}{2}\int_0^1\!\int_0^1 (x^3y + xy^3)\,dx\,dy = \frac{3}{2}\cdot\frac{1}{2} = \frac{3}{4} \cdot \frac{1}{2}$$

(Both integrals give $1/4 \cdot 1/2 = 1/8$; total $= 3/2 \cdot 1/4 = 3/8$... work it out.)

By symmetry $E[X] = E[Y]$. Find $E[X]$ using $f_X(x) = \frac{3}{2}(x^2+1/3)$:

$$E[X] = \int_0^1 x \cdot \frac{3}{2}\left(x^2+\frac{1}{3}\right)dx = \frac{3}{2}\left(\frac{1}{4}+\frac{1}{6}\right) = \frac{3}{2}\cdot\frac{5}{12} = \frac{5}{8}$$

## Exam Gotchas

- $E[XY] = E[X]E[Y]$ only when independent. In general, compute via double integral.
- Cov$= 0$ does **not** mean independent. Always verify independence separately."""

THEORY["mv.correlation"] = r"""## Why This Exists

Covariance has units (dollars², hours², etc.) and is hard to interpret directly.
Correlation standardizes covariance to a dimensionless $[-1, 1]$ scale, making
the strength of the linear relationship easy to read.

## Intuition

Correlation of $+1$ means $X$ and $Y$ move perfectly in sync (one is a positive
linear function of the other). $-1$ means perfectly opposite. $0$ means no linear
relationship — but they could still be nonlinearly dependent.

## The Formula

$$\rho(X,Y) = \frac{\text{Cov}(X,Y)}{\sigma_X\,\sigma_Y} = \frac{\text{Cov}(X,Y)}{\sqrt{\text{Var}(X)}\sqrt{\text{Var}(Y)}}$$

$$\rho \in [-1, 1]$$

### Worked Example

$X$ and $Y$ have Var$(X) = 4$, Var$(Y) = 9$, Cov$(X,Y) = 3$.

$$\rho = \frac{3}{\sqrt{4}\cdot\sqrt{9}} = \frac{3}{2 \times 3} = \frac{1}{2} = 0.5$$

A moderate positive linear relationship.

Now find Var$(X + 2Y)$:

$$\text{Var}(X+2Y) = \text{Var}(X) + 4\,\text{Var}(Y) + 2\cdot 2\cdot\text{Cov}(X,Y) = 4 + 36 + 12 = 52$$

## Key Properties

| $\rho$ | Interpretation |
|---|---|
| $1$ | Perfect positive linear |
| $0$ | No linear relationship |
| $-1$ | Perfect negative linear |

$|\rho| = 1$ iff $Y = aX + b$ with probability 1 (exactly linear).

## Exam Gotchas

- $\rho = 0$ means **uncorrelated**, not independent. Uncorrelated but dependent
  relationships exist (e.g., $Y = X^2$ with symmetric $X$).
- Correlation is unchanged by linear transforms: $\rho(aX+b, cY+d) = \text{sign}(ac)\,\rho(X,Y)$."""

THEORY["mv.expectation_joint"] = r"""## Why This Exists

With multiple random variables, we often need expectations of functions involving
both — E[XY], E[X+Y], E[g(X,Y)]. The rules here are the multi-variable versions
of the single-variable LOTUS and linearity principles.

## Intuition

Linearity of expectation is the most powerful tool in probability: the expected
value of a sum is the sum of the expected values — always, with no independence
required. For products, independence is needed.

## The Formulas

**LOTUS for two variables:**

$$E[g(X,Y)] = \int\!\!\int g(x,y)\,f(x,y)\,dx\,dy$$

**Linearity (always holds, no independence needed):**

$$E[aX + bY + c] = a\,E[X] + b\,E[Y] + c$$

**For independent $X,Y$:**

$$E[XY] = E[X]\,E[Y]$$

### Worked Example

$X$ and $Y$ are independent. $E[X]=3$, $E[Y]=2$, Var$(X)=1$, Var$(Y)=4$.

Find $E[(X-Y)^2]$:

$$E[(X-Y)^2] = E[X^2 - 2XY + Y^2] = E[X^2] - 2E[XY] + E[Y^2]$$

Using $E[X^2] = \text{Var}(X)+(E[X])^2 = 1+9 = 10$ and $E[Y^2] = 4+4 = 8$:

$$= 10 - 2(3)(2) + 8 = 10 - 12 + 8 = 6$$

Alternative: $E[(X-Y)^2] = \text{Var}(X-Y) + (E[X-Y])^2 = (1+4) + (3-2)^2 = 5+1 = 6$ ✓

## Exam Gotchas

- $E[X+Y] = E[X]+E[Y]$ requires **no** independence.
- $E[XY] = E[X]E[Y]$ requires independence.
- For $E[(aX+bY+c)^2]$: expand, use linearity and the $E[X^2]$ shortcut."""

THEORY["mv.conditional_expectation"] = r"""## Why This Exists

$E[Y | X=x]$ is the expected value of $Y$ given that we know $X=x$.
The tower property $E[Y] = E[E[Y|X]]$ is one of the most powerful tools in
probability — it lets you compute expected values in stages.

## Intuition

Think of a two-stage process. Stage 1: choose $X$. Stage 2: conditional on $X$,
generate $Y$. The unconditional mean of $Y$ is the average of the conditional
means, weighted by the probability of each $X$ value.

## The Formulas

**Conditional expectation:**

$$E[Y|X=x] = \int y\,f_{Y|X}(y|x)\,dy$$

$E[Y|X]$ is a **random variable** — a function of the random variable $X$.

**Tower / Law of Total Expectation:**

$$E[Y] = E\!\left[E[Y|X]\right]$$

That is: first compute $E[Y|X=x]$ as a function of $x$, then take expectation
over $X$.

### Worked Example

A random variable $N$ is Uniform on $\{1, 2, 3\}$. Given $N=n$, $X$ is
Uniform$(0, n)$. Find $E[X]$.

**Step 1** — conditional: $E[X|N=n] = n/2$.

**Step 2** — tower:

$$E[X] = E\!\left[\frac{N}{2}\right] = \frac{E[N]}{2} = \frac{2}{2} = 1$$

where $E[N] = (1+2+3)/3 = 2$.

## Exam Gotchas

- $E[Y|X=x]$ is a **number** (for a specific $x$). $E[Y|X]$ is a **random variable**.
- The tower property works even when $X$ is continuous — just use the marginal
  density of $X$ as the "weight".
- Exam favorite: "Find $E[X]$ using iterated expectation" when $X$ depends on
  a latent variable."""

THEORY["mv.double_expectation_variance"] = r"""## Why This Exists

The Law of Total Variance (LTV) decomposes variance into two parts: variance
due to randomness given the conditioning variable, plus variance due to the
variability of the conditional mean itself. It's essential for mixed models
and compound distributions.

## Intuition

Two sources of variability in $Y$:
1. Even knowing $X$, $Y$ still varies (within-group variance).
2. The mean of $Y$ itself varies across different $X$ values (between-group variance).

Total variance = expected within-group + between-group.

## The Formula

$$\text{Var}(Y) = E[\text{Var}(Y|X)] + \text{Var}(E[Y|X])$$

"Expected conditional variance" + "Variance of conditional mean"

## Recipe

1. Compute $\mu(x) = E[Y|X=x]$ as a function of $x$.
2. Compute $v(x) = \text{Var}(Y|X=x)$ as a function of $x$.
3. First term: $E[v(X)] = \int v(x)\,f_X(x)\,dx$ (average the conditional variances).
4. Second term: $\text{Var}(\mu(X)) = E[\mu(X)^2] - (E[\mu(X)])^2$.
5. Add.

### Worked Example

$N \sim \text{Pois}(\lambda)$. Given $N=n$, $X = X_1+\cdots+X_n$ where $X_i \stackrel{iid}{\sim}$ Bernoulli$(p)$.

**Conditional mean:** $E[X|N=n] = np$, so $E[X|N] = Np$.

**Conditional variance:** $\text{Var}(X|N=n) = np(1-p)$, so $\text{Var}(X|N) = Np(1-p)$.

**LTV:**

$$E[\text{Var}(X|N)] = E[Np(1-p)] = \lambda p(1-p)$$

$$\text{Var}(E[X|N]) = \text{Var}(Np) = p^2\text{Var}(N) = p^2\lambda$$

$$\text{Var}(X) = \lambda p(1-p) + \lambda p^2 = \lambda p$$

## Exam Gotchas

- Both terms are non-negative → Var$(Y) \geq$ Var$(E[Y|X])$ always.
- A negative result means arithmetic error.
- The two "E" and "Var" operators alternate: E[Var], Var[E]."""

THEORY["mv.sums"] = r"""## Why This Exists

In insurance and finance, you often deal with totals: total claims, total returns.
The distribution of a sum of independent variables is determined by multiplying
their MGFs — a powerful, unified approach.

## Intuition

The MGF of an independent sum is the product of individual MGFs. If that product
matches the MGF of a known distribution, you've identified the distribution of
the sum without any convolution integrals.

## The Formula

For independent $X_1, \ldots, X_n$:

$$M_{X_1+\cdots+X_n}(t) = M_{X_1}(t)\cdots M_{X_n}(t)$$

## Closed-Form Sum Results

| Components | Sum |
|---|---|
| Independent $N(\mu_i, \sigma_i^2)$ | $N\!\left(\sum\mu_i,\, \sum\sigma_i^2\right)$ |
| Independent $\text{Pois}(\lambda_i)$ | $\text{Pois}\!\left(\sum\lambda_i\right)$ |
| Independent $\text{Gamma}(\alpha_i, \theta)$ (same $\theta$!) | $\text{Gamma}\!\left(\sum\alpha_i,\, \theta\right)$ |
| $n$ independent $\text{Exp}(1/\theta)$ | $\text{Gamma}(n, \theta)$ |

### Worked Example

$X \sim N(3, 4)$, $Y \sim N(7, 9)$, independent. Find the distribution of $X+Y$.

$$X + Y \sim N(3+7,\; 4+9) = N(10, 13)$$

$$P(X+Y > 13) = P\!\left(Z > \frac{13-10}{\sqrt{13}}\right) = P(Z > 0.832) = 1 - \Phi(0.832) \approx 0.2027$$

## Exam Gotchas

- Gamma addition only works when scales $\theta$ are **equal**. If rates differ, use MGF directly.
- Sum of independent normals is normal. Sum of dependent normals may not be.
- For means and variances of sums: $E[\sum X_i] = \sum E[X_i]$ always; $\text{Var}(\sum X_i) = \sum\text{Var}(X_i)$ only when independent."""

THEORY["mv.transformations_multi"] = r"""## Why This Exists

Sometimes you need the joint distribution of new variables $(U,V) = g(X,Y)$.
The Jacobian method extends the univariate change-of-variables to two dimensions.
Key results like "minimum of exponentials" have simple closed-form answers.

## Intuition

Changing from $(X,Y)$ to $(U,V)$ stretches or compresses the probability density.
The Jacobian determinant $|J|$ measures this local stretching factor — you divide
by it to keep total probability equal to 1.

## The Formula

For a bijection $(X,Y) \to (U,V)$ with inverse $(u,v) \to (x,y) = h(u,v)$:

$$f_{U,V}(u,v) = f_{X,Y}(x,y)\cdot\left|\det\begin{pmatrix}\partial x/\partial u & \partial x/\partial v \\ \partial y/\partial u & \partial y/\partial v\end{pmatrix}\right|$$

## Key Shortcut: Minimum of Independent Exponentials

If $X_i \stackrel{iid}{\sim}\text{Exp}(\lambda)$, then:

$$\min(X_1,\ldots,X_n) \sim \text{Exp}(n\lambda)$$

More generally, if $X_i \sim \text{Exp}(\lambda_i)$ independently:

$$\min(X_1,\ldots,X_n) \sim \text{Exp}(\lambda_1+\cdots+\lambda_n)$$

### Worked Example

Three machines fail independently with rates $\lambda_1=1$, $\lambda_2=2$, $\lambda_3=3$.
Time to the first failure:

$$\min(X_1,X_2,X_3) \sim \text{Exp}(1+2+3) = \text{Exp}(6)$$

Expected time to first failure $= 1/6$ time units.

## Exam Gotchas

- Always state the new support after transformation — it changes.
- The Jacobian here is $|\partial(x,y)/\partial(u,v)|$ (of the inverse map), not
  the forward map.
- Minimum of exponentials: rates add (not means)."""

THEORY["mv.order_statistics"] = r"""## Why This Exists

Order statistics capture extremes — the maximum, minimum, or $k$-th smallest
value in a random sample. The maximum of $n$ component lifetimes is the system
lifetime (parallel system). The minimum is the lifetime of a series system.

## Intuition

Draw $n$ values from a distribution. Sort them: $X_{(1)} \leq X_{(2)} \leq \cdots \leq X_{(n)}$.
The largest is $X_{(n)}$ (maximum), the smallest is $X_{(1)}$ (minimum).

$P(\text{max} \leq x) = P(\text{all values} \leq x) = [F(x)]^n$ — all must be below $x$.

## The Formulas

For $n$ iid draws from CDF $F$ and PDF $f$:

**Maximum $X_{(n)}$:**

$$F_{X_{(n)}}(x) = [F(x)]^n, \qquad f_{X_{(n)}}(x) = n[F(x)]^{n-1}f(x)$$

**Minimum $X_{(1)}$:**

$$F_{X_{(1)}}(x) = 1 - [1-F(x)]^n, \qquad f_{X_{(1)}}(x) = n[1-F(x)]^{n-1}f(x)$$

### Worked Example

$n=3$ components with independent lifetimes $X_i \sim \text{Exp}(1)$.
Find $E[\text{system life}]$ for (a) series system (min) and (b) parallel system (max).

**(a) Series:** $X_{(1)} \sim \text{Exp}(3)$, so $E[X_{(1)}] = 1/3$.

**(b) Parallel:** $F_\text{max}(x) = (1-e^{-x})^3$.

$$E[X_{(3)}] = \int_0^\infty [1 - F_\text{max}(x)]\,dx = \int_0^\infty \left[1-(1-e^{-x})^3\right]dx = 1 + \frac{1}{2} + \frac{1}{3} = \frac{11}{6}$$

## Exam Gotchas

- $P(\text{max} \leq x) = [F(x)]^n$, not $[1-F(x)]^n$.
- $P(\text{min} > x) = [1-F(x)]^n = [S(x)]^n$.
- For Exponential min: just use the sum-of-rates shortcut (see mv.transformations_multi)."""

THEORY["mv.clt"] = r"""## Why This Exists

The Central Limit Theorem (CLT) is the mathematical foundation for why the Normal
distribution appears everywhere in statistics. It guarantees that sums of many
independent random variables become approximately normal — regardless of the
original distribution.

## Intuition

Roll a die 100 times and add up the results. Even though each die roll is uniform
on $\{1,\ldots,6\}$, the sum of 100 rolls is approximately normally distributed.
The "averaging out" of individual irregularities produces normality.

## The Formula

For iid $X_1,\ldots,X_n$ with mean $\mu$ and variance $\sigma^2$, as $n \to \infty$:

$$S_n = X_1+\cdots+X_n \stackrel{d}{\approx} N(n\mu,\; n\sigma^2)$$

**Standardized form:**

$$Z_n = \frac{S_n - n\mu}{\sigma\sqrt{n}} \stackrel{d}{\to} N(0,1)$$

## Exam Recipe

1. Identify $\mu$ and $\sigma^2$ for a single draw.
2. $E[S_n] = n\mu$ and $\text{Var}(S_n) = n\sigma^2$.
3. Standardize: $Z = (S_n - n\mu)/(\sigma\sqrt{n})$.
4. Compute $P(S_n \leq s) = \Phi(z)$ where $z = (s - n\mu)/(\sigma\sqrt{n})$.

### Worked Example

Workers each lose on average $\mu = \$500$/year in accidents, with $\sigma = \$200$.
An insurer covers $n=400$ workers. Find the probability total losses exceed $\$210{,}000$.

$$E[S_{400}] = 400 \times 500 = 200{,}000$$

$$\text{SD}(S_{400}) = 200\sqrt{400} = 200 \times 20 = 4{,}000$$

$$P(S_{400} > 210{,}000) = P\!\left(Z > \frac{210{,}000 - 200{,}000}{4{,}000}\right) = P(Z > 2.5) = 1-\Phi(2.5) \approx 0.0062$$

## Exam Gotchas

- CLT is an approximation — valid for large $n$ only. The exam will specify large $n$.
- $\text{Var}(S_n) = n\sigma^2$, not $n\sigma$. Standard deviation is $\sigma\sqrt{n}$.
- For sample means: $\text{SD}(\bar{X}) = \sigma/\sqrt{n}$ (divide by $\sqrt{n}$, not multiply)."""

THEORY["mv.moment_inequalities"] = r"""## Why This Exists

Sometimes you don't know the exact distribution, only the mean or variance.
Markov's and Chebyshev's inequalities give probability bounds using only these
partial summaries — no distribution assumed.

## Intuition

Markov: if the average income is $50{,}000, at most half the people can earn
more than $100{,}000. The mean constrains how much probability can be in the tail.

Chebyshev: standard deviation measures spread. If SD $= \$10{,}000$, the probability
of being more than $\$30{,}000$ away from the mean is at most $(10/30)^2 = 1/9$.

## The Formulas

**Markov's Inequality** (requires $X \geq 0$):

$$P(X \geq a) \leq \frac{E[X]}{a}, \quad a > 0$$

**Chebyshev's Inequality** (any distribution with finite variance):

$$P(|X - \mu| \geq k\sigma) \leq \frac{1}{k^2}$$

Equivalently: $P(|X-\mu| \geq c) \leq \dfrac{\sigma^2}{c^2}$

### Worked Example

$X$ has mean 10 and variance 4 (so $\sigma = 2$).

**Markov** (requires $X \geq 0$): $P(X \geq 25) \leq 10/25 = 0.40$.

**Chebyshev**: $P(|X-10| \geq 6) \leq 4/36 = 1/9 \approx 0.111$.

So $P(X \geq 16) \leq P(|X-10| \geq 6) \leq 1/9$.

(These are worst-case bounds. The true probabilities could be much smaller.)

## Exam Gotchas

- **Markov requires $X \geq 0$.** Never apply it to a variable that can be negative.
- Chebyshev gives an **upper bound** only — and often a loose one.
- "At least $k$ standard deviations away" → Chebyshev with $k$.
  "At least $a$ in absolute value" → use Chebyshev with $c = a$ and $\sigma^2$."""


def main() -> None:
    out = Path("data/concept_theory.json")
    out.write_text(
        json.dumps(THEORY, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Wrote {len(THEORY)} entries to {out}")
    missing = {
        "gp.set_theory", "gp.combinatorics", "gp.axioms", "gp.conditional",
        "gp.independence", "gp.bayes", "gp.counting_prob",
        "uv.rv_basics", "uv.expectation", "uv.variance", "uv.moments",
        "uv.mgf", "uv.transformations", "uv.percentiles",
        "uv.bernoulli", "uv.binomial", "uv.geometric", "uv.negbinomial",
        "uv.hypergeometric", "uv.poisson", "uv.discrete_uniform",
        "uv.continuous_uniform", "uv.exponential", "uv.gamma", "uv.normal",
        "uv.beta", "uv.lognormal", "uv.chisquare", "uv.pareto", "uv.weibull",
        "mv.joint", "mv.marginal", "mv.conditional_dist", "mv.independence_rv",
        "mv.covariance", "mv.correlation", "mv.expectation_joint",
        "mv.conditional_expectation", "mv.double_expectation_variance",
        "mv.sums", "mv.transformations_multi", "mv.order_statistics",
        "mv.clt", "mv.moment_inequalities",
    } - THEORY.keys()
    if missing:
        print(f"WARNING: missing entries for: {sorted(missing)}")


if __name__ == "__main__":
    main()
