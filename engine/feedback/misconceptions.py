"""
Misconception taxonomy: distractor tag → explanatory note.
Also provides best-effort identification of which misconception a wrong answer represents.
"""
from __future__ import annotations

NOTE_MAP: dict[str, str] = {
    "complement": (
        "You found the complement. The question asks for the probability itself, "
        "not 1 minus it. Check whether the event in the question matches what you computed."
    ),
    "tail_flip": (
        "You computed the wrong tail. If asked P(X ≥ k), use 1 - P(X ≤ k-1); "
        "if asked P(X ≤ k), use the CDF directly — do not subtract from 1."
    ),
    "var_sd_swap": (
        "You swapped variance and standard deviation. "
        "Variance = σ², standard deviation = σ = √Variance. "
        "Check which one the problem asks for."
    ),
    "mean_var_swap": (
        "You found the other moment. "
        "Double-check whether the problem asks for E[X] (the mean) or Var(X) (the variance)."
    ),
    "off_by_one": (
        "You are off by one. Check the support boundary carefully — "
        "the sum or CDF may start at 0, not 1, or the index k differs by ±1."
    ),
    "forgot_normalization": (
        "You forgot to divide by the total probability P(E). "
        "In Bayes' theorem, the denominator P(E) = Σ P(Hᵢ)·P(E|Hᵢ) normalizes the result."
    ),
    "forgot_independence": (
        "You multiplied probabilities as if the events were independent, but they are not. "
        "Use P(A∩B) = P(A|B)·P(B) instead of P(A)·P(B)."
    ),
    "ignored_without_replacement": (
        "Sampling is without replacement here — use the hypergeometric distribution, "
        "not the binomial. The binomial applies only when sampling with replacement."
    ),
    "wrong_param_form": (
        "Watch the parameterization. For Exponential(λ), λ is the rate and the mean is 1/λ. "
        "Plugging in λ where 1/λ belongs (or vice versa) is a common error."
    ),
    "generic": (
        "Your answer does not match. Work through the solution steps above to find "
        "where your calculation diverged from the correct method."
    ),
}


def identify_tag(
    kind: str,
    ask: str,
    params: dict,
    user_val: float,
    correct_val: float,
) -> str:
    """
    Best-effort identification of which distractor the user chose.
    Returns a tag from NOTE_MAP, defaulting to 'generic'.
    """
    def _close(a: float, b: float, tol: float = 5e-4) -> bool:
        try:
            return abs(a - b) <= tol
        except Exception:
            return False

    # Universal checks
    if _close(user_val, 1 - correct_val):
        return "complement"

    if _close(user_val, correct_val ** 0.5) or _close(user_val, correct_val ** 2):
        if ask in ("variance", "sd", "var_of_sum"):
            return "var_sd_swap"

    # Kind-specific checks
    if kind == "binomial":
        import numpy as np
        from scipy.stats import binom as binom_dist
        n, p = params["n"], params["p"]
        k = params.get("k", 0)
        q = round(1 - p, 2)
        if ask == "pmf_eq":
            if _close(user_val, round(float(binom_dist.cdf(k, n, p)), 4)):
                return "tail_flip"
            if _close(user_val, round(float(binom_dist.pmf(k + 1, n, p)), 4)):
                return "off_by_one"
        if ask == "cdf_ge":
            if _close(user_val, round(float(binom_dist.cdf(k, n, p)), 4)):
                return "tail_flip"
        if ask == "cdf_le":
            if _close(user_val, round(float(binom_dist.sf(k - 1, n, p)), 4)):
                return "tail_flip"
        if ask == "mean" and _close(user_val, round(n * p * q, 4)):
            return "mean_var_swap"
        if ask == "variance" and _close(user_val, round(n * p, 4)):
            return "mean_var_swap"

    if kind == "geometric":
        p = params["p"]
        q = round(1 - p, 2)
        if ask == "mean" and _close(user_val, round(q / p ** 2, 4)):
            return "mean_var_swap"
        if ask == "variance" and _close(user_val, round(1 / p, 4)):
            return "mean_var_swap"

    if kind == "poisson":
        lam = params["lam"]
        k = params.get("k", 0)
        from scipy.stats import poisson
        if ask == "cdf_ge":
            if _close(user_val, round(float(poisson.cdf(k, lam)), 4)):
                return "tail_flip"
        if ask == "cdf_le":
            if _close(user_val, round(float(poisson.sf(k, lam)), 4)):
                return "tail_flip"

    if kind == "hypergeometric":
        from scipy.stats import binom as binom_dist
        N, K, n, k = params["N"], params["K"], params["n"], params.get("k", 0)
        binom_ans = round(float(binom_dist.pmf(k, n, K / N)), 4)
        if ask == "pmf_eq" and _close(user_val, binom_ans):
            return "ignored_without_replacement"

    if kind == "counting_prob" and ask == "draw_prob":
        from scipy.stats import binom as binom_dist
        N, K, n, k = params.get("N"), params.get("K"), params.get("n"), params.get("k")
        if all(v is not None for v in (N, K, n, k)):
            binom_ans = round(float(binom_dist.pmf(k, n, K / N)), 4)
            if _close(user_val, binom_ans):
                return "ignored_without_replacement"

    if kind == "exponential":
        lam = params["lam"]
        if ask == "mean" and _close(user_val, round(lam, 4)):
            return "wrong_param_form"

    if kind == "bayes" and ask == "posterior":
        priors = params["priors"]
        likes = params["likelihoods"]
        unnorm = round(priors[0] * likes[0], 4)
        if _close(user_val, unnorm):
            return "forgot_normalization"

    if kind in ("variance_generic",) and ask == "sd":
        if _close(user_val, correct_val ** 2):
            return "var_sd_swap"
    if kind in ("variance_generic",) and ask == "variance":
        if _close(user_val, correct_val ** 0.5):
            return "var_sd_swap"

    if kind == "continuous_uniform":
        a, b = params["a"], params["b"]
        if ask == "mean" and _close(user_val, round((b - a) ** 2 / 12, 4)):
            return "mean_var_swap"
        if ask == "variance" and _close(user_val, round((a + b) / 2, 4)):
            return "mean_var_swap"

    return "generic"


def get_note(tag: str) -> str:
    """Return the note text for a given misconception tag."""
    return NOTE_MAP.get(tag, NOTE_MAP["generic"])
