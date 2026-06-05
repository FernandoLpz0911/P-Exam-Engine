#!/usr/bin/env python3
"""Write data/concept_theory.json with Markdown theory for all 44 Exam P concepts."""
import json
from pathlib import Path

THEORY: dict[str, str] = {}

THEORY["gp.set_theory"] = r"""## Set Theory & Venn Diagrams

**Union:** $P(A \cup B) = P(A) + P(B) - P(A \cap B)$

**Complement:** $P(A^c) = 1 - P(A)$

**De Morgan's laws:** $(A \cup B)^c = A^c \cap B^c$ and $(A \cap B)^c = A^c \cup B^c$

## Three-Event Inclusion-Exclusion

$$P(A \cup B \cup C) = P(A)+P(B)+P(C) - P(A\cap B) - P(A\cap C) - P(B\cap C) + P(A\cap B\cap C)$$

**Gotchas:**
- Always subtract pairwise intersections, then add back the triple intersection.
- "Neither A nor B" = $P(A^c \cap B^c) = 1 - P(A \cup B)$."""

THEORY["gp.combinatorics"] = r"""## Counting Rules

| Formula | When to use |
|---|---|
| $n!$ | Arrange all $n$ distinct objects in order |
| $P(n,r) = \frac{n!}{(n-r)!}$ | Choose $r$ from $n$, **order matters** |
| $\binom{n}{r} = \frac{n!}{r!(n-r)!}$ | Choose $r$ from $n$, **order doesn't matter** |
| $\frac{n!}{n_1!\, n_2!\cdots n_k!}$ | Partition $n$ objects into groups of sizes $n_1,\ldots,n_k$ |

**Gotchas:**
- Does swapping two choices yield a different outcome? If yes → permutation. If no → combination.
- The multinomial denominator has one factorial per group, not per item."""

THEORY["gp.axioms"] = r"""## Probability Axioms

Kolmogorov's axioms (all probabilities must satisfy these):
- $P(A) \geq 0$ for every event $A$
- $P(\Omega) = 1$
- Mutually exclusive events: $P(A \cup B) = P(A) + P(B)$

## Addition Rule (General)

$$P(A \cup B) = P(A) + P(B) - P(A \cap B)$$

For mutually exclusive events $P(A \cap B)=0$, so the subtracted term drops.

**Gotcha:** Mutually exclusive ($A \cap B = \emptyset$) is **not** the same as independent."""

THEORY["gp.conditional"] = r"""## Conditional Probability

$$P(A \mid B) = \frac{P(A \cap B)}{P(B)}, \quad P(B) > 0$$

Conditioning means restricting the sample space to $B$ and re-normalizing.

## Multiplication Rule

$$P(A \cap B) = P(A \mid B)\cdot P(B) = P(B \mid A)\cdot P(A)$$

**Chain rule (3 events):**

$$P(A \cap B \cap C) = P(A)\cdot P(B \mid A)\cdot P(C \mid A \cap B)$$

**Gotchas:**
- $P(A \mid B) \neq P(B \mid A)$ — switching the conditioning is the classic base-rate error.
- Denominator must be $P(B)$, not 1."""

THEORY["gp.independence"] = r"""## Independence of Events

$A$ and $B$ are **independent** if and only if:

$$P(A \cap B) = P(A)\cdot P(B)$$

Equivalently: $P(A \mid B) = P(A)$ (knowing $B$ gives no information about $A$).

## Mutual Independence (Three Events)

All four conditions must hold: the three pairwise products **and** the triple product:

$$P(A\cap B\cap C) = P(A)\,P(B)\,P(C)$$

**Gotchas:**
- Pairwise independence alone does **not** imply mutual independence.
- Mutually exclusive events with positive probability are **never** independent."""

THEORY["gp.bayes"] = r"""## Law of Total Probability

For a partition $\{H_1,\ldots,H_n\}$ of the sample space:

$$P(B) = \sum_{i=1}^n P(B \mid H_i)\,P(H_i)$$

## Bayes' Theorem

$$P(H_i \mid B) = \frac{P(B \mid H_i)\,P(H_i)}{P(B)}$$

**Mnemonic:** posterior $\propto$ likelihood $\times$ prior.

## Exam Strategy

Draw a probability tree: branches are hypotheses $H_i$, leaves are the observation $B$.
The denominator $P(B)$ is always the total probability formula across all branches.

**Gotcha:** The problem asks for the posterior $P(H_i \mid B)$, not the prior $P(H_i)$."""

THEORY["gp.counting_prob"] = r"""## Counting-Based Probability

When outcomes are **equally likely**:

$$P(\text{event}) = \frac{\text{favorable outcomes}}{\text{total outcomes}}$$

## Common Setups

| Scenario | Numerator | Denominator |
|---|---|---|
| Choose $k$ items from $N$ | ways to pick favorable $k$ | $\binom{N}{k}$ |
| Arrange $n$ objects | favorable arrangements | $n!$ |

**Gotchas:**
- Count ordered vs unordered **consistently** in numerator and denominator.
- "At least one" is almost always easier via the complement: $1 - P(\text{none})$."""

THEORY["uv.rv_basics"] = r"""## Discrete vs Continuous RVs

| | Discrete PMF $p(x)$ | Continuous PDF $f(x)$ |
|---|---|---|
| Valid condition | $p(x)\geq0$, $\sum p(x)=1$ | $f(x)\geq0$, $\int f=1$ |
| Point probability | $P(X=x)=p(x)$ | $P(X=x)=0$ always |
| Interval probability | $\sum_{a\leq x\leq b}p(x)$ | $\int_a^b f(x)\,dx$ |

## CDF

$$F(x) = P(X \leq x)$$

For continuous $X$: $f(x)=F'(x)$ and $P(a<X<b)=F(b)-F(a)$.

**Gotchas:**
- For continuous distributions, $P(X=c)=0$. Use intervals.
- To find a normalizing constant $c$: set the integral (or sum) to 1 and solve for $c$."""

THEORY["uv.expectation"] = r"""## Expected Value

**Discrete:** $E[X] = \sum_x x\,p(x)$

**Continuous:** $E[X] = \int_{-\infty}^{\infty} x\,f(x)\,dx$

## Linearity (Always Holds)

$$E[aX + b] = a\,E[X] + b$$

## LOTUS (Law of the Unconscious Statistician)

$$E[g(X)] = \int g(x)\,f(x)\,dx$$

Don't derive the density of $g(X)$ first — plug $g(x)$ directly into the integral.

**Gotchas:**
- $E[g(X)] \neq g(E[X])$ in general (Jensen's inequality).
- Linearity holds for **any** RVs — they don't need to be independent."""

THEORY["uv.variance"] = r"""## Variance

$$\text{Var}(X) = E[X^2] - (E[X])^2$$

## Scaling Rules

$$\text{Var}(aX + b) = a^2\,\text{Var}(X)$$

Adding a constant $b$ shifts the distribution but does **not** change the spread.

## Variance of a Sum (Independent)

$$\text{Var}(X + Y) = \text{Var}(X) + \text{Var}(Y) \quad \text{if } X \perp Y$$

Standard deviation: $\text{SD}(X) = \sqrt{\text{Var}(X)}$

**Gotchas:**
- Var uses $a^2$, not $a$. The SD uses $|a|$, not $a^2$.
- $\text{SD}(X+Y) \neq \text{SD}(X)+\text{SD}(Y)$ in general."""

THEORY["uv.moments"] = r"""## Raw and Central Moments

**$k$-th raw moment:** $\mu_k' = E[X^k]$

**$k$-th central moment:** $\mu_k = E[(X-\mu)^k]$

## The Shortcut You Actually Need

$$E[X^2] = \text{Var}(X) + (E[X])^2$$

This relationship appears constantly on Exam P. Memorize it.

## Higher Moments

- **Skewness** (3rd central moment): measures asymmetry.
- **Kurtosis** (4th central moment): measures tail heaviness.

Both are rarely computed from scratch on Exam P. Know the $E[X^2]$ shortcut."""

THEORY["uv.mgf"] = r"""## Moment Generating Function

$$M_X(t) = E[e^{tX}], \quad t \in (-h, h)$$

## Extracting Moments

$$E[X] = M'(0), \quad E[X^2] = M''(0), \quad E[X^k] = M^{(k)}(0)$$

## Key MGFs

| Distribution | $M(t)$ | Valid for |
|---|---|---|
| $N(\mu,\sigma^2)$ | $e^{\mu t + \sigma^2 t^2/2}$ | all $t$ |
| $\text{Exp}(\lambda)$ (rate) | $\frac{\lambda}{\lambda - t}$ | $t < \lambda$ |
| $\text{Pois}(\lambda)$ | $e^{\lambda(e^t-1)}$ | all $t$ |
| $\text{Gamma}(\alpha,\theta)$ | $(1-\theta t)^{-\alpha}$ | $t < 1/\theta$ |
| $\text{Bin}(n,p)$ | $(1-p+pe^t)^n$ | all $t$ |

**Gotcha:** The MGF uniquely identifies the distribution — if $M_X = M_Y$, then $X\stackrel{d}{=}Y$."""

THEORY["uv.transformations"] = r"""## CDF Method (Always Works)

1. Write $F_Y(y) = P(Y \leq y) = P(g(X) \leq y)$.
2. Express in terms of $X$ and use the known CDF $F_X$.
3. Differentiate: $f_Y(y) = F_Y'(y)$.

## Change-of-Variables (Monotone $g$)

$$f_Y(y) = f_X\!\left(g^{-1}(y)\right)\cdot\left|\frac{d}{dy}g^{-1}(y)\right|$$

The Jacobian $|dx/dy|$ must be the absolute value.

**Gotchas:**
- Always state the new support of $Y$ — it changes under $g$.
- For a two-piece function (e.g. $Y=|X|$), sum contributions from each branch.
- CDF method is safer when $g$ is not monotone."""

THEORY["uv.percentiles"] = r"""## Percentile Definition

The **$p$-th percentile** $x_p$ satisfies $F(x_p) = p$.

To find it: invert the CDF.

## Median

The **median** is the 50th percentile: solve $F(m) = 0.5$.

## Mode

The **mode** maximizes the PDF. Set $f'(x) = 0$ and check boundary points.

## Quick Formulas

| Distribution | $p$-th percentile |
|---|---|
| $\text{Exp}(\lambda)$ | $x_p = -\ln(1-p)/\lambda$ |
| $U(a,b)$ | $x_p = a + p(b-a)$ |

**Gotcha:** Median $\neq$ mean unless the distribution is symmetric."""

THEORY["uv.bernoulli"] = r"""## Bernoulli Distribution

Single trial: success with probability $p$, failure with probability $q = 1-p$.

$$P(X=1)=p, \quad P(X=0)=q$$

$$E[X] = p, \quad \text{Var}(X) = pq = p(1-p)$$

## Role

Bernoulli is the building block of the Binomial: a sum of $n$ independent Bernoulli$(p)$ trials is Binomial$(n,p)$.

**Gotchas:**
- $\text{Var}(X) = pq$, not $p^2$ or just $p$.
- Variance is maximized at $p=0.5$ and equals 0 at $p=0$ or $p=1$."""

THEORY["uv.binomial"] = r"""## Binomial Distribution $X \sim \text{Bin}(n,p)$

**PMF:** $P(X=k) = \binom{n}{k}p^k(1-p)^{n-k}$, $\quad k=0,1,\ldots,n$

$$E[X] = np, \qquad \text{Var}(X) = np(1-p)$$

**When to use:** fixed $n$ independent trials, each with the same success probability $p$.

## Key Tail Identities

$$P(X \geq k) = 1 - P(X \leq k-1)$$

$$P(X > k) = 1 - P(X \leq k)$$

**Gotchas:**
- $P(X \geq k) \neq 1 - P(X \leq k)$. Off-by-one errors are common.
- Sampling **without replacement** → use Hypergeometric, not Binomial."""

THEORY["uv.geometric"] = r"""## Geometric Distribution (Trials Until 1st Success)

**PMF:** $P(X=k) = (1-p)^{k-1}p$, $\quad k=1,2,3,\ldots$

**CDF:** $P(X \leq k) = 1-(1-p)^k$, $\quad P(X \geq k) = (1-p)^{k-1}$

$$E[X] = \frac{1}{p}, \qquad \text{Var}(X) = \frac{1-p}{p^2}$$

## Memoryless Property

$$P(X > m+n \mid X > m) = P(X > n)$$

Past failures don't make future success more or less likely.

**Gotchas:**
- Support is $\{1,2,\ldots\}$, not $\{0,1,\ldots\}$. Confirm the problem's convention.
- Geometric is the **only** memoryless discrete distribution."""

THEORY["uv.negbinomial"] = r"""## Negative Binomial ($r$-th Success)

$X$ = number of **trials** until the $r$-th success.

**PMF:** $P(X=k) = \binom{k-1}{r-1}p^r(1-p)^{k-r}$, $\quad k=r, r+1, \ldots$

$$E[X] = \frac{r}{p}, \qquad \text{Var}(X) = \frac{r(1-p)}{p^2}$$

## Relation to Geometric

Negative Binomial$(r,p)$ = sum of $r$ independent Geometric$(p)$ trials.

**Gotcha:** The PMF chooses $k-1$ positions for the first $r-1$ successes (the final success is always in position $k$). Don't count the last trial in the binomial coefficient."""

THEORY["uv.hypergeometric"] = r"""## Hypergeometric Distribution

Draw $n$ items **without replacement** from a population of $N$ ($K$ successes, $N-K$ failures).

**PMF:** $P(X=k) = \dfrac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}$

$$E[X] = n\frac{K}{N}, \qquad \text{Var}(X) = n\frac{K}{N}\cdot\frac{N-K}{N}\cdot\frac{N-n}{N-1}$$

The factor $\frac{N-n}{N-1}$ is the **finite-population correction**.

**Gotchas:**
- Key cue: "without replacement" → Hypergeometric, not Binomial.
- The mean is the same as Binomial with $p=K/N$, but the variance is smaller."""

THEORY["uv.poisson"] = r"""## Poisson Distribution $X \sim \text{Pois}(\lambda)$

**PMF:** $P(X=k) = \dfrac{e^{-\lambda}\lambda^k}{k!}$, $\quad k=0,1,2,\ldots$

$$E[X] = \lambda, \qquad \text{Var}(X) = \lambda$$

**MGF:** $M(t) = e^{\lambda(e^t-1)}$

## Key Properties

- Mean equals variance (the hallmark of Poisson).
- Sum of independent Poissons: $X+Y \sim \text{Pois}(\lambda_1+\lambda_2)$.
- Poisson as Binomial limit: $n\to\infty$, $p\to0$, $np=\lambda$ fixed.

**Gotcha:** $P(X\geq1) = 1-P(X=0) = 1-e^{-\lambda}$. Very common exam question."""

THEORY["uv.discrete_uniform"] = r"""## Discrete Uniform on $\{1,2,\ldots,n\}$

**PMF:** $P(X=k) = \dfrac{1}{n}$ for $k=1,2,\ldots,n$

$$E[X] = \frac{n+1}{2}, \qquad \text{Var}(X) = \frac{n^2-1}{12}$$

**Intuition:** Mean is the midpoint of $\{1,\ldots,n\}$. Variance comes from the sum-of-squares formula.

**General support $\{a,\ldots,b\}$:**

$$E[X]=\frac{a+b}{2}, \qquad \text{Var}(X)=\frac{(b-a)(b-a+2)}{12}$$

**Gotcha:** The variance formula $\frac{n^2-1}{12}$ applies only when the support is $\{1,\ldots,n\}$."""

THEORY["uv.continuous_uniform"] = r"""## Continuous Uniform $X \sim U(a,b)$

**PDF:** $f(x) = \dfrac{1}{b-a}$ for $x \in (a,b)$, zero elsewhere

**CDF:** $F(x) = \dfrac{x-a}{b-a}$ for $x \in [a,b]$

$$E[X] = \frac{a+b}{2}, \qquad \text{Var}(X) = \frac{(b-a)^2}{12}$$

## Probability of an Interval

$$P(c < X < d) = \frac{d-c}{b-a} \qquad (a \leq c < d \leq b)$$

Just the fraction of the total width — no integration needed.

**Gotchas:**
- $\text{Var} = (b-a)^2/12$, not $(b-a)/12$. The numerator is squared.
- $U(0,1)$ is the special case $\text{Beta}(1,1)$."""

THEORY["uv.exponential"] = r"""## Exponential Distribution $X \sim \text{Exp}(\lambda)$

**PDF:** $f(x) = \lambda e^{-\lambda x}$, $\quad x > 0$

**CDF / Survival:**

$$F(x) = 1 - e^{-\lambda x}, \qquad S(x) = P(X>x) = e^{-\lambda x}$$

$$E[X] = \frac{1}{\lambda}, \qquad \text{Var}(X) = \frac{1}{\lambda^2}$$

## Memoryless Property

$$P(X > s+t \mid X > s) = P(X > t) = e^{-\lambda t}$$

## Percentile

$$x_p = \frac{-\ln(1-p)}{\lambda}$$

**Gotchas:**
- $E[X]=1/\lambda$, **not** $\lambda$. Mean is the reciprocal of the rate.
- Memoryless is unique to the Exponential among continuous distributions."""

THEORY["uv.gamma"] = r"""## Gamma Distribution $X \sim \text{Gamma}(\alpha, \theta)$

Shape $\alpha>0$, scale $\theta>0$ (SOA convention: $\theta = 1/\text{rate}$).

**PDF:** $f(x) = \dfrac{x^{\alpha-1}e^{-x/\theta}}{\theta^\alpha\,\Gamma(\alpha)}$, $\quad x>0$

$$E[X] = \alpha\theta, \qquad \text{Var}(X) = \alpha\theta^2$$

**MGF:** $M(t) = (1-\theta t)^{-\alpha}$, $\quad t < 1/\theta$

## Special Cases

| Parameters | Distribution |
|---|---|
| $\alpha=1$ | Exponential with mean $\theta$ |
| Integer $\alpha=r$ | Erlang — sum of $r$ iid $\text{Exp}(1/\theta)$ |
| $\alpha=k/2$, $\theta=2$ | Chi-square with $k$ degrees of freedom |

**Gotcha:** SOA uses scale $\theta$. Some textbooks use rate $\beta=1/\theta$. Confirm before plugging in."""

THEORY["uv.normal"] = r"""## Normal Distribution $X \sim N(\mu, \sigma^2)$

**Standardization:**

$$Z = \frac{X - \mu}{\sigma} \sim N(0,1)$$

## Computing Probabilities

$$P(a < X < b) = \Phi\!\left(\frac{b-\mu}{\sigma}\right) - \Phi\!\left(\frac{a-\mu}{\sigma}\right)$$

where $\Phi$ is the standard normal CDF (look it up in the SOA table).

**MGF:** $M(t) = e^{\mu t + \sigma^2 t^2/2}$

## Key Properties

- Linear transform: $aX+b \sim N(a\mu+b,\, a^2\sigma^2)$.
- Sum of independent normals is normal (add means, add variances).

**Gotcha:** For negative $z$: $\Phi(-z) = 1-\Phi(z)$. Tables typically only give $z \geq 0$."""

THEORY["uv.beta"] = r"""## Beta Distribution $X \sim \text{Beta}(\alpha, \beta)$

**Support:** $(0,1)$ — natural for probabilities and proportions.

**PDF:** $f(x) = \dfrac{x^{\alpha-1}(1-x)^{\beta-1}}{B(\alpha,\beta)}$, where $B(\alpha,\beta)=\dfrac{\Gamma(\alpha)\Gamma(\beta)}{\Gamma(\alpha+\beta)}$

$$E[X] = \frac{\alpha}{\alpha+\beta}, \qquad \text{Var}(X) = \frac{\alpha\beta}{(\alpha+\beta)^2(\alpha+\beta+1)}$$

## Special Cases

- $\alpha=\beta=1$: Uniform$(0,1)$.
- $\alpha=\beta$: symmetric distribution with mean 0.5.

**Gotcha:** The mean $\alpha/(\alpha+\beta)$ is the key formula. Variance is rarely computed from scratch on Exam P."""

THEORY["uv.lognormal"] = r"""## Lognormal Distribution

$X$ is lognormal if $\ln X \sim N(\mu, \sigma^2)$.

$$E[X] = e^{\mu + \sigma^2/2}$$

$$\text{Var}(X) = \left(e^{\sigma^2}-1\right)e^{2\mu+\sigma^2}$$

## Computing Probabilities

$$P(X \leq x) = \Phi\!\left(\frac{\ln x - \mu}{\sigma}\right)$$

Convert to a normal probability by taking the log.

**Gotchas:**
- $\mu$ and $\sigma^2$ are the mean and variance of $\ln X$, **not** of $X$.
- $E[X] \neq e^\mu$. The correction factor $e^{\sigma^2/2} > 1$ always inflates the mean."""

THEORY["uv.chisquare"] = r"""## Chi-Square Distribution $\chi^2(k)$

A special case of Gamma: shape $\alpha=k/2$, scale $\theta=2$.

$$E[X] = k, \qquad \text{Var}(X) = 2k$$

## Origin

If $Z_1,\ldots,Z_k$ are independent $N(0,1)$, then $Z_1^2+\cdots+Z_k^2 \sim \chi^2(k)$.

## Additive Property

Independent $\chi^2(m) + \chi^2(n) \sim \chi^2(m+n)$ (same-scale Gamma addition).

**Gotcha:** Var $=2k$, not $k$. Students often write Var $=k$ by analogy with Poisson. It's $2k$."""

THEORY["uv.pareto"] = r"""## Pareto Distribution (SOA Parameterization)

Shape $\alpha>0$, scale $\theta>0$.

**PDF:** $f(x) = \dfrac{\alpha\theta^\alpha}{(x+\theta)^{\alpha+1}}$, $\quad x>0$

**Survival:** $S(x) = \left(\dfrac{\theta}{x+\theta}\right)^\alpha$

$$E[X] = \frac{\theta}{\alpha-1} \quad (\alpha>1), \qquad \text{Var}(X) = \frac{\alpha\theta^2}{(\alpha-1)^2(\alpha-2)} \quad (\alpha>2)$$

## Heavy Tail

Pareto decays polynomially — much slower than Exponential. High values are far more likely.

**Gotchas:**
- Mean exists only when $\alpha>1$; variance only when $\alpha>2$.
- Use the survival function formula directly for $P(X>x)$ — avoid integrating the PDF."""

THEORY["uv.weibull"] = r"""## Weibull Distribution (SOA Parameterization)

Shape $\alpha>0$, scale $\theta>0$.

**CDF / Survival:**

$$F(x) = 1 - e^{-(x/\theta)^\alpha}, \qquad S(x) = e^{-(x/\theta)^\alpha}, \quad x>0$$

$$E[X] = \theta\,\Gamma\!\left(1+\frac{1}{\alpha}\right)$$

## Hazard Rate Behavior

- $\alpha < 1$: decreasing hazard (early failures).
- $\alpha = 1$: constant hazard (reduces to Exponential with mean $\theta$).
- $\alpha > 1$: increasing hazard (wear-out).

**Gotchas:**
- Use the CDF directly for survival problems — avoid integrating the PDF.
- When $\alpha=1$: $E[X]=\theta\Gamma(2)=\theta\cdot1=\theta$, confirming the Exponential special case."""

THEORY["mv.joint"] = r"""## Joint Distributions

**Discrete:** joint PMF $p(x,y)=P(X=x,Y=y)$; $\sum_x\sum_y p(x,y)=1$.

**Continuous:** joint PDF $f(x,y)\geq0$; $\int\!\!\int f(x,y)\,dx\,dy=1$.

## Probability Over a Region

$$P((X,Y)\in R) = \int\!\!\int_R f(x,y)\,dx\,dy$$

Set up iterated integrals carefully — the inner limits often depend on the outer variable.

**Gotchas:**
- Always draw the support region first. Triangular regions ($0<x<y<1$) change the limits.
- To find a normalizing constant: set the double integral equal to 1 and solve."""

THEORY["mv.marginal"] = r"""## Marginal Distributions

Integrate (or sum) out the variable you don't want:

$$f_X(x) = \int_{-\infty}^{\infty} f(x,y)\,dy, \qquad f_Y(y) = \int_{-\infty}^{\infty} f(x,y)\,dx$$

For discrete: replace integrals with sums.

## Identifying Integration Limits

When the support is triangular, the limits of the inner integral depend on the outer variable.

**Example:** if $0<x<y<1$, then $f_X(x) = \int_x^1 f(x,y)\,dy$.

**Gotchas:**
- After marginalizing, verify $\int f_X(x)\,dx=1$ as a sanity check.
- Limits of integration are the hardest part — draw the region."""

THEORY["mv.conditional_dist"] = r"""## Conditional Distribution

$$f_{Y\mid X}(y\mid x) = \frac{f(x,y)}{f_X(x)}, \quad f_X(x)>0$$

## Recipe

1. Find joint PDF $f(x,y)$.
2. Compute marginal $f_X(x) = \int f(x,y)\,dy$.
3. Divide: $f_{Y\mid X}(y\mid x) = f(x,y)\,/\,f_X(x)$.
4. Identify the support of $y$ given the fixed $x$.

**Gotchas:**
- The conditional PDF is a function of $y$ only — treat $x$ as a fixed constant.
- The conditional support in $y$ may depend on the fixed value of $x$."""

THEORY["mv.independence_rv"] = r"""## Independence of Random Variables

$X$ and $Y$ are independent if and only if:

$$f(x,y) = f_X(x)\cdot f_Y(y) \quad \text{for all } (x,y)$$

## Quick Test (Both Conditions Must Hold)

- Does $f(x,y)$ factor into $g(x)\cdot h(y)$ with no mixing terms?
- Is the support a **rectangle** (ranges of $X$ and $Y$ don't depend on each other)?

**Gotchas:**
- A triangular support (e.g. $0<x<y<1$) immediately implies dependence.
- $\text{Cov}(X,Y)=0$ (uncorrelated) does **not** imply independence."""

THEORY["mv.covariance"] = r"""## Covariance

$$\text{Cov}(X,Y) = E[XY] - E[X]\,E[Y]$$

**Computing $E[XY]$:**

$$E[XY] = \int\!\!\int xy\,f(x,y)\,dx\,dy$$

## Variance of a Sum

$$\text{Var}(X+Y) = \text{Var}(X) + \text{Var}(Y) + 2\,\text{Cov}(X,Y)$$

For independent $X,Y$: $\text{Cov}(X,Y)=0$, so the cross-term vanishes.

## Key Properties

$$\text{Cov}(X,X) = \text{Var}(X), \qquad \text{Cov}(aX+b,\,cY+d) = ac\,\text{Cov}(X,Y)$$

**Gotcha:** $E[XY]=E[X]E[Y]$ only when $X$ and $Y$ are **independent**."""

THEORY["mv.correlation"] = r"""## Correlation Coefficient

$$\rho(X,Y) = \frac{\text{Cov}(X,Y)}{\sigma_X\,\sigma_Y}, \quad \rho \in [-1,1]$$

## Interpretation

| $\rho$ | Meaning |
|---|---|
| $1$ | Perfect positive linear relationship |
| $-1$ | Perfect negative linear relationship |
| $0$ | No **linear** relationship |

**Gotcha:** $\rho=0$ (uncorrelated) does **not** mean independent. Zero correlation only rules out a linear relationship; nonlinear dependence is still possible."""

THEORY["mv.expectation_joint"] = r"""## LOTUS for Two Variables

$$E[g(X,Y)] = \int\!\!\int g(x,y)\,f(x,y)\,dx\,dy$$

## Linearity (Always True)

$$E[aX + bY + c] = a\,E[X] + b\,E[Y] + c$$

No independence required — linearity of expectation is universal.

## Product of Independent RVs

$$E[XY] = E[X]\,E[Y] \quad \text{if } X \perp Y$$

**Gotcha:** $E[XY]=E[X]E[Y]$ requires independence. In general, compute via the double integral using the joint PDF."""

THEORY["mv.conditional_expectation"] = r"""## Conditional Expectation

$$E[Y \mid X=x] = \int y\,f_{Y\mid X}(y\mid x)\,dy$$

$E[Y\mid X]$ is a **random variable** — a function of $X$.

## Tower / Law of Total Expectation

$$E[Y] = E\!\left[E[Y \mid X]\right]$$

## Exam Pattern

1. Compute $E[Y\mid X=x]$ as a function of $x$.
2. Then take expectation over $X$: $E[E[Y\mid X]]$.

**Gotchas:**
- $E[Y\mid X=x]$ is a number. $E[Y\mid X]$ is a random variable (a function of the r.v. $X$).
- Tower property is often the fastest route when the conditional mean is simple."""

THEORY["mv.double_expectation_variance"] = r"""## Law of Total Variance

$$\text{Var}(Y) = E\!\left[\text{Var}(Y\mid X)\right] + \text{Var}\!\left(E[Y\mid X]\right)$$

**Mnemonic:** "Expected conditional variance + variance of conditional mean."

## Recipe

1. Find $\text{Var}(Y\mid X=x)$ as a function of $x$.
2. Find $E[Y\mid X=x]$ as a function of $x$.
3. Compute $E[\text{Var}(Y\mid X)]$ (expectation over $X$).
4. Compute $\text{Var}(E[Y\mid X])$ (variance over $X$).
5. Add the two terms.

**Gotcha:** Both terms are non-negative, so $\text{Var}(Y) \geq \text{Var}(E[Y\mid X])$ always. A negative result means arithmetic error."""

THEORY["mv.sums"] = r"""## Distributions of Sums (MGF Method)

For **independent** $X_1,\ldots,X_n$:

$$M_{X_1+\cdots+X_n}(t) = M_{X_1}(t)\cdots M_{X_n}(t)$$

Match the product to a known MGF to identify the distribution of the sum.

## Closed-Form Sum Results

| Components | Sum |
|---|---|
| Independent $N(\mu_i,\sigma_i^2)$ | $N\!\left(\sum\mu_i,\sum\sigma_i^2\right)$ |
| Independent $\text{Pois}(\lambda_i)$ | $\text{Pois}\!\left(\sum\lambda_i\right)$ |
| Independent $\text{Gamma}(\alpha_i,\theta)$, **same $\theta$** | $\text{Gamma}\!\left(\sum\alpha_i,\theta\right)$ |
| $n$ independent $\text{Exp}(1/\theta)$ | $\text{Gamma}(n,\theta)$ |

**Gotcha:** The Gamma-sum rule requires the **same scale** $\theta$. Different scales don't combine into a Gamma."""

THEORY["mv.transformations_multi"] = r"""## Jacobian Method

For a bijection $(X,Y)\to(U,V)$, the joint PDF transforms as:

$$f_{U,V}(u,v) = f_{X,Y}(x,y)\cdot|J|^{-1}$$

where $|J| = \left|\det\begin{pmatrix}\partial u/\partial x & \partial u/\partial y \\ \partial v/\partial x & \partial v/\partial y\end{pmatrix}\right|$.

## Common Shortcut

**Minimum of independent Exponentials:**

$$\min(X_1,\ldots,X_n) \sim \text{Exp}(n\lambda) \quad \text{if } X_i \sim \text{Exp}(\lambda) \text{ iid}$$

**Gotchas:**
- Always state the new support of $(U,V)$ — it changes with the transformation.
- The Jacobian determinant must be taken as an absolute value."""

THEORY["mv.order_statistics"] = r"""## Order Statistics

For $n$ iid draws from CDF $F$ and PDF $f$:

## Maximum $X_{(n)}$ and Minimum $X_{(1)}$

$$F_{X_{(n)}}(x) = [F(x)]^n, \qquad F_{X_{(1)}}(x) = 1-[1-F(x)]^n$$

$$f_{X_{(n)}}(x) = n[F(x)]^{n-1}f(x), \qquad f_{X_{(1)}}(x) = n[1-F(x)]^{n-1}f(x)$$

## Key Probability Facts

$$P(\text{all} > t) = [1-F(t)]^n, \qquad P(\text{max} \leq t) = [F(t)]^n$$

$$P(\text{max} > t) = 1 - [F(t)]^n$$

**Gotchas:**
- Max CDF is $F^n$, not $(1-F)^n$.
- Independence of the draws is required for these formulas."""

THEORY["mv.clt"] = r"""## Central Limit Theorem

For iid $X_1,\ldots,X_n$ with mean $\mu$ and variance $\sigma^2$:

$$S_n = X_1+\cdots+X_n \approx N(n\mu,\, n\sigma^2) \quad \text{for large } n$$

$$\bar{X} = \frac{S_n}{n} \approx N\!\left(\mu,\frac{\sigma^2}{n}\right)$$

## Exam Recipe

1. Identify $\mu$ and $\sigma^2$ for a single draw.
2. Find $E[S_n]=n\mu$ and $\text{Var}(S_n)=n\sigma^2$.
3. Standardize: $Z = (S_n - n\mu)/(\sigma\sqrt{n})$.
4. Use the standard normal table.

**Gotcha:** CLT gives an approximation, not an exact distribution. The problem will specify a large $n$ to justify its use."""

THEORY["mv.moment_inequalities"] = r"""## Markov's Inequality

Requires $X \geq 0$ and $a > 0$:

$$P(X \geq a) \leq \frac{E[X]}{a}$$

## Chebyshev's Inequality

For any RV with finite variance:

$$P(|X-\mu| \geq k\sigma) \leq \frac{1}{k^2}$$

Equivalently: $P(|X-\mu| \geq c) \leq \sigma^2/c^2$.

## When to Use

These give distribution-free probability bounds when the exact distribution is unknown.

**Gotchas:**
- Markov requires $X \geq 0$. Chebyshev works for any distribution.
- Both give **upper bounds** — the true probability is often much smaller."""


def main() -> None:
    out = Path("data/concept_theory.json")
    out.write_text(json.dumps(THEORY, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(THEORY)} entries to {out}")


if __name__ == "__main__":
    main()
