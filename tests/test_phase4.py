"""
Phase 4 tests — deterministic feedback module.

P4.5 (non-negotiable): solve() final answer matches generate() correct_answer
for every generator kind/ask, at the same params.
"""
from __future__ import annotations

import math

import pytest
from fastapi.testclient import TestClient

from engine.feedback.compose import compose_feedback
from engine.feedback.misconceptions import NOTE_MAP, get_note, identify_tag
from engine.feedback.solve import solve
from engine.generation.base import generate
from engine.main import app

# ── Helpers ───────────────────────────────────────────────────────────────────

TOL = 5e-4  # generous: both sides round to 4dp so max drift is 1e-4


def _crosscheck(kind: str, ask: str, ranges: dict, seed: int = 42) -> None:
    """Assert solve() answer matches generate() correct_answer for given seed."""
    problem = generate(kind, ask, ranges, seed)
    solved = solve(kind, ask, problem.params)
    assert not math.isnan(solved.answer), (
        f"solve({kind}/{ask}) returned NaN — missing solver?"
    )
    assert abs(solved.answer - problem.correct_answer) <= TOL, (
        f"Crosscheck FAILED for {kind}/{ask}: "
        f"solve={solved.answer}, generate={problem.correct_answer}"
    )
    assert len(solved.steps) >= 1, "Solved must have at least one step"


# ── P4.5 cross-check: every generator kind/ask ───────────────────────────────

class TestCrosscheck:
    """solve() answer == generate() correct_answer for every (kind, ask) pair."""

    # — Discrete —

    def test_bernoulli_mean(self):
        _crosscheck("bernoulli", "mean", {"p": [0.1, 0.9]})

    def test_bernoulli_variance(self):
        _crosscheck("bernoulli", "variance", {"p": [0.1, 0.9]})

    def test_binomial_pmf_eq(self):
        _crosscheck("binomial", "pmf_eq", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_binomial_cdf_le(self):
        _crosscheck("binomial", "cdf_le", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_binomial_cdf_ge(self):
        _crosscheck("binomial", "cdf_ge", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_binomial_mean(self):
        _crosscheck("binomial", "mean", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_binomial_variance(self):
        _crosscheck("binomial", "variance", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_geometric_pmf_eq(self):
        _crosscheck("geometric", "pmf_eq", {"p": [0.1, 0.6]})

    def test_geometric_cdf_ge(self):
        _crosscheck("geometric", "cdf_ge", {"p": [0.1, 0.6]})

    def test_geometric_mean(self):
        _crosscheck("geometric", "mean", {"p": [0.1, 0.6]})

    def test_geometric_variance(self):
        _crosscheck("geometric", "variance", {"p": [0.1, 0.6]})

    def test_negbinomial_pmf_eq(self):
        _crosscheck("negbinomial", "pmf_eq", {"r": [2, 6], "p": [0.2, 0.6]})

    def test_negbinomial_mean(self):
        _crosscheck("negbinomial", "mean", {"r": [2, 6], "p": [0.2, 0.6]})

    def test_negbinomial_variance(self):
        _crosscheck("negbinomial", "variance", {"r": [2, 6], "p": [0.2, 0.6]})

    def test_hypergeometric_pmf_eq(self):
        _crosscheck(
            "hypergeometric", "pmf_eq",
            {"N": [10, 40], "K": [3, 20], "n": [2, 8]},
        )

    def test_hypergeometric_mean(self):
        _crosscheck(
            "hypergeometric", "mean",
            {"N": [10, 40], "K": [3, 20], "n": [2, 8]},
        )

    def test_poisson_pmf_eq(self):
        _crosscheck("poisson", "pmf_eq", {"lam": [0.5, 8.0]})

    def test_poisson_cdf_le(self):
        _crosscheck("poisson", "cdf_le", {"lam": [0.5, 8.0]})

    def test_poisson_cdf_ge(self):
        _crosscheck("poisson", "cdf_ge", {"lam": [0.5, 8.0]})

    def test_poisson_mean(self):
        _crosscheck("poisson", "mean", {"lam": [0.5, 8.0]})

    def test_discrete_uniform_mean(self):
        _crosscheck("discrete_uniform", "mean", {"n": [4, 12]})

    def test_discrete_uniform_variance(self):
        _crosscheck("discrete_uniform", "variance", {"n": [4, 12]})

    def test_discrete_uniform_pmf_eq(self):
        _crosscheck("discrete_uniform", "pmf_eq", {"n": [4, 12]})

    # — Continuous —

    def test_continuous_uniform_prob_interval(self):
        _crosscheck(
            "continuous_uniform", "prob_interval",
            {"a": [0, 5], "b": [6, 12]},
        )

    def test_continuous_uniform_mean(self):
        _crosscheck("continuous_uniform", "mean", {"a": [0, 5], "b": [6, 12]})

    def test_continuous_uniform_variance(self):
        _crosscheck(
            "continuous_uniform", "variance", {"a": [0, 5], "b": [6, 12]}
        )

    def test_continuous_uniform_percentile(self):
        _crosscheck(
            "continuous_uniform", "percentile", {"a": [0, 5], "b": [6, 12]}
        )

    def test_exponential_survival(self):
        _crosscheck("exponential", "survival", {"lam": [0.2, 3.0]})

    def test_exponential_prob_interval(self):
        _crosscheck("exponential", "prob_interval", {"lam": [0.2, 3.0]})

    def test_exponential_mean(self):
        _crosscheck("exponential", "mean", {"lam": [0.2, 3.0]})

    def test_exponential_percentile(self):
        _crosscheck("exponential", "percentile", {"lam": [0.2, 3.0]})

    def test_exponential_memoryless(self):
        _crosscheck("exponential", "memoryless", {"lam": [0.2, 3.0]})

    def test_gamma_mean(self):
        _crosscheck(
            "gamma", "mean", {"alpha": [1.0, 5.0], "theta": [0.5, 3.0]}
        )

    def test_gamma_variance(self):
        _crosscheck(
            "gamma", "variance", {"alpha": [1.0, 5.0], "theta": [0.5, 3.0]}
        )

    def test_gamma_prob_interval(self):
        _crosscheck(
            "gamma", "prob_interval",
            {"alpha": [1.0, 5.0], "theta": [0.5, 3.0]},
        )

    def test_normal_prob_interval(self):
        _crosscheck("normal", "prob_interval", {"mu": [-5, 20], "sigma": [1, 8]})

    def test_normal_survival(self):
        _crosscheck("normal", "survival", {"mu": [-5, 20], "sigma": [1, 8]})

    def test_normal_percentile(self):
        _crosscheck("normal", "percentile", {"mu": [-5, 20], "sigma": [1, 8]})

    def test_normal_standardize(self):
        _crosscheck("normal", "standardize", {"mu": [-5, 20], "sigma": [1, 8]})

    def test_beta_mean(self):
        _crosscheck("beta", "mean", {"alpha": [1, 5], "beta": [1, 5]})

    def test_beta_prob_interval(self):
        _crosscheck("beta", "prob_interval", {"alpha": [1, 5], "beta": [1, 5]})

    def test_lognormal_mean(self):
        _crosscheck("lognormal", "mean", {"mu": [0, 2], "sigma": [0.2, 1.0]})

    def test_lognormal_prob_interval(self):
        _crosscheck(
            "lognormal", "prob_interval",
            {"mu": [0, 2], "sigma": [0.2, 1.0]},
        )

    def test_chisquare_mean(self):
        _crosscheck("chisquare", "mean", {"k": [1, 10]})

    def test_chisquare_variance(self):
        _crosscheck("chisquare", "variance", {"k": [1, 10]})

    # — General probability —

    def test_set_ie_union_prob(self):
        _crosscheck("set_inclusion_exclusion", "union_prob", {})

    def test_set_ie_complement_prob(self):
        _crosscheck("set_inclusion_exclusion", "complement_prob", {})

    def test_combinatorics_ncr(self):
        _crosscheck(
            "combinatorics", "nCr", {"n": [4, 12], "r": [2, 6]}, seed=7
        )

    def test_combinatorics_npr(self):
        _crosscheck(
            "combinatorics", "nPr", {"n": [4, 12], "r": [2, 6]}, seed=7
        )

    def test_combinatorics_multinomial(self):
        _crosscheck(
            "combinatorics", "multinomial", {"n": [4, 12], "r": [2, 6]}, seed=7
        )

    def test_addition_rule_union(self):
        _crosscheck("addition_rule", "union_prob", {})

    def test_addition_rule_either_or(self):
        _crosscheck("addition_rule", "either_or", {})

    def test_conditional_cond_prob(self):
        _crosscheck("conditional", "cond_prob", {})

    def test_conditional_joint_from_cond(self):
        _crosscheck("conditional", "joint_from_cond", {})

    def test_independence_is_independent(self):
        _crosscheck("independence", "is_independent", {})

    def test_independence_joint_indep(self):
        _crosscheck("independence", "joint_indep", {})

    def test_bayes_posterior(self):
        _crosscheck(
            "bayes", "posterior", {"n_hypotheses": [2, 3]}, seed=99
        )

    def test_counting_prob_draw(self):
        _crosscheck("counting_prob", "draw_prob", {})

    def test_counting_prob_arrangement(self):
        _crosscheck("counting_prob", "arrangement_prob", {})

    def test_density_basics_normalize(self):
        _crosscheck("density_basics", "normalize_constant", {})

    def test_density_basics_cdf(self):
        _crosscheck("density_basics", "cdf_from_pdf", {})

    def test_density_basics_interval(self):
        _crosscheck("density_basics", "prob_interval", {})

    def test_expectation_generic_mean(self):
        _crosscheck("expectation_generic", "mean", {})

    def test_expectation_generic_lotus(self):
        _crosscheck("expectation_generic", "lotus", {})

    def test_variance_generic_variance(self):
        _crosscheck("variance_generic", "variance", {})

    def test_variance_generic_sd(self):
        _crosscheck("variance_generic", "sd", {})

    def test_mgf_moment(self):
        _crosscheck("mgf", "moment_from_mgf", {})

    def test_mgf_identify(self):
        _crosscheck("mgf", "identify_dist_from_mgf", {})

    def test_transformation_cdf_method(self):
        _crosscheck("transformation_univariate", "cdf_method", {})

    def test_transformation_pdf(self):
        _crosscheck("transformation_univariate", "pdf_of_transform", {})

    def test_percentile_percentile(self):
        _crosscheck("percentile", "percentile", {})

    def test_percentile_median(self):
        _crosscheck("percentile", "median", {})

    # — Multivariate —

    def test_joint_basics_normalize(self):
        _crosscheck("joint_basics", "normalize_constant", {})

    def test_joint_basics_region(self):
        _crosscheck("joint_basics", "joint_prob_region", {})

    def test_marginal_pdf(self):
        _crosscheck("marginal", "marginal_pdf", {})

    def test_marginal_prob(self):
        _crosscheck("marginal", "marginal_prob", {})

    def test_conditional_dist_cond_prob(self):
        _crosscheck("conditional_dist", "cond_prob", {})

    def test_independence_rv(self):
        _crosscheck("independence_rv", "is_independent", {})

    def test_covariance_cov(self):
        _crosscheck("covariance", "covariance", {})

    def test_covariance_var_of_sum(self):
        _crosscheck("covariance", "var_of_sum", {})

    def test_correlation(self):
        _crosscheck("correlation", "correlation", {})

    def test_expectation_joint_exy(self):
        _crosscheck("expectation_joint", "E_XY", {})

    def test_expectation_joint_esum(self):
        _crosscheck("expectation_joint", "E_sum", {})

    def test_conditional_expectation_cond(self):
        _crosscheck("conditional_expectation", "cond_expectation", {})

    def test_conditional_expectation_double(self):
        _crosscheck("conditional_expectation", "double_expectation", {})

    def test_total_variance(self):
        _crosscheck("total_variance", "total_variance", {})

    def test_sum_distribution_mean(self):
        _crosscheck("sum_distribution", "sum_mean_var", {})

    def test_sum_distribution_var(self):
        _crosscheck("sum_distribution", "identify_sum_dist", {})

    def test_order_statistics_max(self):
        _crosscheck("order_statistics", "max_cdf", {"n": [2, 6]})

    def test_order_statistics_min(self):
        _crosscheck("order_statistics", "min_cdf", {"n": [2, 6]})

    def test_order_statistics_min_max_prob(self):
        _crosscheck("order_statistics", "min_max_prob", {"n": [2, 6]})

    def test_clt_prob(self):
        _crosscheck("clt", "clt_prob", {"n": [20, 100]})

    def test_clt_sum_prob(self):
        _crosscheck("clt", "clt_sum_prob", {"n": [20, 100]})

    def test_chebyshev_bound(self):
        _crosscheck("chebyshev", "chebyshev_bound", {})

    def test_markov_bound(self):
        _crosscheck("chebyshev", "markov_bound", {})


# ── Misconception taxonomy completeness ───────────────────────────────────────

class TestMisconceptions:
    def test_all_tags_have_notes(self):
        required = {
            "complement", "tail_flip", "var_sd_swap", "mean_var_swap",
            "off_by_one", "forgot_normalization", "forgot_independence",
            "ignored_without_replacement", "wrong_param_form", "generic",
        }
        assert required.issubset(NOTE_MAP.keys())

    def test_get_note_returns_string(self):
        for tag in NOTE_MAP:
            note = get_note(tag)
            assert isinstance(note, str) and len(note) > 10

    def test_unknown_tag_returns_generic(self):
        note = get_note("nonexistent_tag_xyz")
        assert note == NOTE_MAP["generic"]

    def test_complement_identified(self):
        # answer=0.3 → distractor 0.7 = 1-0.3 → complement
        tag = identify_tag("binomial", "pmf_eq", {"n": 10, "p": 0.3, "k": 3},
                           user_val=0.7, correct_val=0.3)
        assert tag == "complement"

    def test_wrong_param_exponential(self):
        # correct=1/lam=0.5, user guesses lam=2.0
        tag = identify_tag("exponential", "mean", {"lam": 2.0},
                           user_val=2.0, correct_val=0.5)
        assert tag == "wrong_param_form"

    def test_ignored_without_replacement(self):
        from scipy.stats import binom as binom_dist
        params = {"N": 20, "K": 6, "n": 4, "k": 2}
        binom_ans = round(float(binom_dist.pmf(2, 4, 6 / 20)), 4)
        from scipy.stats import hypergeom
        correct = round(float(hypergeom.pmf(2, 20, 6, 4)), 4)
        tag = identify_tag("hypergeometric", "pmf_eq", params,
                           user_val=binom_ans, correct_val=correct)
        assert tag == "ignored_without_replacement"


# ── compose_feedback ─────────────────────────────────────────────────────────

class TestComposeFeedback:
    def test_wrong_answer_has_note_and_steps(self):
        params = {"n": 10, "p": 0.3, "k": 3}
        fb = compose_feedback("binomial", "pmf_eq", params,
                              user_answer="0.9000", is_correct=False)
        assert fb["note"] is not None
        assert len(fb["solution_steps"]) >= 1

    def test_correct_answer_no_note(self):
        params = {"p": 0.4}
        fb = compose_feedback("bernoulli", "mean", params,
                              user_answer="0.4000", is_correct=True)
        assert fb["note"] is None
        assert len(fb["solution_steps"]) >= 1

    def test_steps_contain_param_values(self):
        # Rendered steps must reference the actual numbers from params
        params = {"n": 8, "p": 0.25, "k": 2}
        fb = compose_feedback("binomial", "pmf_eq", params,
                              user_answer="0.9000", is_correct=False)
        all_text = " ".join(fb["solution_steps"])
        assert "8" in all_text and "0.25" in all_text

    def test_unknown_kind_returns_empty_steps_no_crash(self):
        fb = compose_feedback("nonexistent_kind", "some_ask", {},
                              user_answer="0", is_correct=False)
        assert "solution_steps" in fb


# ── P4.7 retry queue unit tests ──────────────────────────────────────────────

class TestRetryQueue:
    def setup_method(self):
        from engine.scheduler import retry
        retry.clear()

    def test_enqueue_dequeue(self):
        from engine.scheduler import retry
        retry.enqueue("uv.exponential", "exponential", "mean")
        entry = retry.dequeue()
        assert entry == {"concept_id": "uv.exponential", "kind": "exponential",
                         "ask": "mean"}

    def test_dequeue_empty_returns_none(self):
        from engine.scheduler import retry
        assert retry.dequeue() is None

    def test_pending_count(self):
        from engine.scheduler import retry
        retry.enqueue("uv.normal", "normal", "cdf")
        assert retry.pending() == 1
        retry.dequeue()
        assert retry.pending() == 0

    def test_wrong_answer_enqueues_retry(self, seeded_db):
        from engine.scheduler import retry
        retry.clear()
        session_id = client.post("/session").json()["session_id"]
        nxt = client.get(f"/next?session_id={session_id}").json()
        if nxt["item_id"] is None or nxt["choices"] is None:
            pytest.skip("No MC problem available")
        from engine.db.dao import get_interaction_correct_answer
        correct = get_interaction_correct_answer(nxt["item_id"])
        wrong = next((c for c in nxt["choices"] if c != correct), None)
        if wrong is None:
            pytest.skip("No distinct wrong choice found")
        resp = client.post("/answer", json={
            "item_id": nxt["item_id"], "user_answer": wrong, "elapsed_ms": 0
        }).json()
        if resp["is_correct"] is False:
            assert retry.pending() == 1

    def test_correct_answer_no_enqueue(self, seeded_db):
        from engine.scheduler import retry
        retry.clear()
        session_id = client.post("/session").json()["session_id"]
        nxt = client.get(f"/next?session_id={session_id}").json()
        if nxt["item_id"] is None:
            pytest.skip("No items due")
        from engine.db.dao import get_interaction_correct_answer
        correct = get_interaction_correct_answer(nxt["item_id"])
        if correct in (None, "N/A"):
            pytest.skip("No correct answer stored")
        client.post("/answer", json={
            "item_id": nxt["item_id"], "user_answer": correct, "elapsed_ms": 0
        })
        assert retry.pending() == 0


# ── Endpoint integration (P4.6) ───────────────────────────────────────────────

client = TestClient(app)


class TestAnswerEndpointP4:
    def test_answer_returns_solution_steps(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        nxt = client.get(f"/next?session_id={session_id}").json()
        if nxt["item_id"] is None:
            pytest.skip("No items due")
        resp = client.post("/answer", json={
            "item_id": nxt["item_id"], "user_answer": "0", "elapsed_ms": 1000
        }).json()
        assert "solution_steps" in resp
        assert isinstance(resp["solution_steps"], list)

    def test_wrong_answer_returns_note(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        nxt = client.get(f"/next?session_id={session_id}").json()
        if nxt["item_id"] is None or nxt["choices"] is None:
            pytest.skip("No MC problem available")
        from engine.db.dao import get_interaction_correct_answer
        correct = get_interaction_correct_answer(nxt["item_id"])
        wrong = next(
            (c for c in nxt["choices"] if c != correct), None
        )
        if wrong is None:
            pytest.skip("No distinct wrong choice found")
        resp = client.post("/answer", json={
            "item_id": nxt["item_id"],
            "user_answer": wrong,
            "elapsed_ms": 2000,
        }).json()
        if resp["is_correct"] is False:
            assert resp["note"] is not None

    def test_correct_answer_note_is_none(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        nxt = client.get(f"/next?session_id={session_id}").json()
        if nxt["item_id"] is None:
            pytest.skip("No items due")
        from engine.db.dao import get_interaction_correct_answer
        correct = get_interaction_correct_answer(nxt["item_id"])
        if correct in (None, "N/A"):
            pytest.skip("No correct answer stored")
        resp = client.post("/answer", json={
            "item_id": nxt["item_id"],
            "user_answer": correct,
            "elapsed_ms": 1000,
        }).json()
        if resp["is_correct"] is True:
            assert resp["note"] is None
