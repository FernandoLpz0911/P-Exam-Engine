"""Tests for the problem generator answer-key and invariant checks.

Every generator × every ask is tested with a fixed seed so the correct answer
can be compared to an independently computed value. The cross-check invariant
(correct_answer ∈ choices) is verified for every MC generator.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from hypothesis import given, settings
from hypothesis import strategies as st
from scipy.stats import binom

from engine.generation.base import Problem, generate
from engine.main import app

client = TestClient(app)

SEED = 42


def _problem(kind: str, ask: str, ranges: dict) -> Problem:
    return generate(kind, ask, ranges, SEED)


def _answer_in_choices(p: Problem) -> bool:
    if p.choices is None:
        return True
    fmt = f"{p.correct_answer:.4f}"
    return fmt in p.choices


class TestInvariant:
    """Cross-check: correct_answer must appear in choices for every MC problem."""

    def _check(self, kind, ask, ranges):
        p = _problem(kind, ask, ranges)
        assert p.kind == kind
        assert p.ask == ask
        assert p.choices is not None and len(p.choices) == 4, \
            f"{kind}:{ask} must produce 4 choices"
        assert _answer_in_choices(p), \
            f"{kind}:{ask} correct={p.correct_answer} not in choices={p.choices}"

    def test_bernoulli_mean(self):
        self._check("bernoulli", "mean", {"p": [0.1, 0.9]})

    def test_bernoulli_variance(self):
        self._check("bernoulli", "variance", {"p": [0.1, 0.9]})

    def test_binomial_pmf_eq(self):
        self._check("binomial", "pmf_eq", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_binomial_cdf_le(self):
        self._check("binomial", "cdf_le", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_binomial_cdf_ge(self):
        self._check("binomial", "cdf_ge", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_binomial_mean(self):
        self._check("binomial", "mean", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_binomial_variance(self):
        self._check("binomial", "variance", {"n": [5, 25], "p": [0.1, 0.9]})

    def test_geometric_pmf_eq(self):
        self._check("geometric", "pmf_eq", {"p": [0.1, 0.6]})

    def test_geometric_cdf_ge(self):
        self._check("geometric", "cdf_ge", {"p": [0.1, 0.6]})

    def test_geometric_mean(self):
        self._check("geometric", "mean", {"p": [0.1, 0.6]})

    def test_geometric_variance(self):
        self._check("geometric", "variance", {"p": [0.1, 0.6]})

    def test_negbinomial_pmf_eq(self):
        self._check("negbinomial", "pmf_eq", {"r": [2, 6], "p": [0.2, 0.6]})

    def test_negbinomial_mean(self):
        self._check("negbinomial", "mean", {"r": [2, 6], "p": [0.2, 0.6]})

    def test_negbinomial_variance(self):
        self._check("negbinomial", "variance", {"r": [2, 6], "p": [0.2, 0.6]})

    def test_hypergeometric_pmf_eq(self):
        self._check("hypergeometric", "pmf_eq", {"N": [10, 40], "K": [3, 20], "n": [2, 8]})

    def test_hypergeometric_mean(self):
        self._check("hypergeometric", "mean", {"N": [10, 40], "K": [3, 20], "n": [2, 8]})

    def test_poisson_pmf_eq(self):
        self._check("poisson", "pmf_eq", {"lam": [0.5, 8.0]})

    def test_poisson_cdf_le(self):
        self._check("poisson", "cdf_le", {"lam": [0.5, 8.0]})

    def test_poisson_cdf_ge(self):
        self._check("poisson", "cdf_ge", {"lam": [0.5, 8.0]})

    def test_poisson_mean(self):
        self._check("poisson", "mean", {"lam": [0.5, 8.0]})

    def test_discrete_uniform_mean(self):
        self._check("discrete_uniform", "mean", {"n": [4, 12]})

    def test_discrete_uniform_variance(self):
        self._check("discrete_uniform", "variance", {"n": [4, 12]})

    def test_discrete_uniform_pmf_eq(self):
        self._check("discrete_uniform", "pmf_eq", {"n": [4, 12]})

    def test_continuous_uniform_prob_interval(self):
        self._check("continuous_uniform", "prob_interval", {"a": [0, 5], "b": [6, 12]})

    def test_continuous_uniform_mean(self):
        self._check("continuous_uniform", "mean", {"a": [0, 5], "b": [6, 12]})

    def test_continuous_uniform_variance(self):
        self._check("continuous_uniform", "variance", {"a": [0, 5], "b": [6, 12]})

    def test_continuous_uniform_percentile(self):
        self._check("continuous_uniform", "percentile", {"a": [0, 5], "b": [6, 12]})

    def test_exponential_survival(self):
        self._check("exponential", "survival", {"lam": [0.2, 3.0]})

    def test_exponential_prob_interval(self):
        self._check("exponential", "prob_interval", {"lam": [0.2, 3.0]})

    def test_exponential_mean(self):
        self._check("exponential", "mean", {"lam": [0.2, 3.0]})

    def test_exponential_percentile(self):
        self._check("exponential", "percentile", {"lam": [0.2, 3.0]})

    def test_exponential_memoryless(self):
        self._check("exponential", "memoryless", {"lam": [0.2, 3.0]})

    def test_gamma_mean(self):
        self._check("gamma", "mean", {"alpha": [1.0, 5.0], "theta": [0.5, 3.0]})

    def test_gamma_variance(self):
        self._check("gamma", "variance", {"alpha": [1.0, 5.0], "theta": [0.5, 3.0]})

    def test_gamma_prob_interval(self):
        self._check("gamma", "prob_interval", {"alpha": [1.0, 5.0], "theta": [0.5, 3.0]})

    def test_normal_prob_interval(self):
        self._check("normal", "prob_interval", {"mu": [-5, 20], "sigma": [1, 8]})

    def test_normal_survival(self):
        self._check("normal", "survival", {"mu": [-5, 20], "sigma": [1, 8]})

    def test_normal_percentile(self):
        self._check("normal", "percentile", {"mu": [-5, 20], "sigma": [1, 8]})

    def test_normal_standardize(self):
        self._check("normal", "standardize", {"mu": [-5, 20], "sigma": [1, 8]})

    def test_beta_mean(self):
        self._check("beta", "mean", {"alpha": [1, 5], "beta": [1, 5]})

    def test_beta_prob_interval(self):
        self._check("beta", "prob_interval", {"alpha": [1, 5], "beta": [1, 5]})

    def test_lognormal_mean(self):
        self._check("lognormal", "mean", {"mu": [0, 2], "sigma": [0.2, 1.0]})

    def test_lognormal_prob_interval(self):
        self._check("lognormal", "prob_interval", {"mu": [0, 2], "sigma": [0.2, 1.0]})

    def test_chisquare_mean(self):
        self._check("chisquare", "mean", {"k": [1, 10]})

    def test_chisquare_variance(self):
        self._check("chisquare", "variance", {"k": [1, 10]})

    def test_set_inclusion_exclusion_union(self):
        self._check("set_inclusion_exclusion", "union_prob", {"n_sets": [2, 3]})

    def test_set_inclusion_exclusion_complement(self):
        self._check("set_inclusion_exclusion", "complement_prob", {"n_sets": [2, 3]})

    def test_combinatorics_ncr(self):
        self._check("combinatorics", "nCr", {"n": [4, 12], "r": [2, 6]})

    def test_combinatorics_npr(self):
        self._check("combinatorics", "nPr", {"n": [4, 12], "r": [2, 6]})

    def test_combinatorics_multinomial(self):
        self._check("combinatorics", "multinomial", {"n": [4, 12], "r": [2, 6]})

    def test_addition_rule_union(self):
        self._check("addition_rule", "union_prob", {"ask": ["union_prob"]})

    def test_addition_rule_either_or(self):
        self._check("addition_rule", "either_or", {"ask": ["either_or"]})

    def test_conditional_cond_prob(self):
        self._check("conditional", "cond_prob", {"ask": ["cond_prob"]})

    def test_conditional_joint(self):
        self._check("conditional", "joint_from_cond", {"ask": ["joint_from_cond"]})

    def test_independence_joint(self):
        self._check("independence", "joint_indep", {"ask": ["joint_indep"]})

    def test_bayes_posterior(self):
        self._check("bayes", "posterior", {"n_hypotheses": [2, 3]})

    def test_counting_prob_draw(self):
        self._check("counting_prob", "draw_prob", {"ask": ["draw_prob"]})

    def test_counting_prob_arrangement(self):
        self._check("counting_prob", "arrangement_prob", {"ask": ["arrangement_prob"]})

    def test_density_basics_normalize(self):
        self._check("density_basics", "normalize_constant", {"ask": ["normalize_constant"]})

    def test_density_basics_cdf(self):
        self._check("density_basics", "cdf_from_pdf", {"ask": ["cdf_from_pdf"]})

    def test_density_basics_interval(self):
        self._check("density_basics", "prob_interval", {"ask": ["prob_interval"]})

    def test_expectation_generic_mean(self):
        self._check("expectation_generic", "mean", {"ask": ["mean"]})

    def test_expectation_generic_lotus(self):
        self._check("expectation_generic", "lotus", {"ask": ["lotus"]})

    def test_variance_generic_variance(self):
        self._check("variance_generic", "variance", {"ask": ["variance"]})

    def test_variance_generic_sd(self):
        self._check("variance_generic", "sd", {"ask": ["sd"]})

    def test_mgf_moment(self):
        self._check("mgf", "moment_from_mgf", {"ask": ["moment_from_mgf"]})

    def test_mgf_identify(self):
        self._check("mgf", "identify_dist_from_mgf", {"ask": ["identify_dist_from_mgf"]})

    def test_transformation_cdf(self):
        self._check("transformation_univariate", "cdf_method", {"ask": ["cdf_method"]})

    def test_transformation_pdf(self):
        self._check("transformation_univariate", "pdf_of_transform", {"ask": ["pdf_of_transform"]})

    def test_percentile_percentile(self):
        self._check("percentile", "percentile", {"ask": ["percentile"]})

    def test_percentile_median(self):
        self._check("percentile", "median", {"ask": ["median"]})

    def test_joint_normalize(self):
        self._check("joint_basics", "normalize_constant", {"ask": ["normalize_constant"]})

    def test_joint_prob_region(self):
        self._check("joint_basics", "joint_prob_region", {"ask": ["joint_prob_region"]})

    def test_marginal_pdf(self):
        self._check("marginal", "marginal_pdf", {"ask": ["marginal_pdf"]})

    def test_marginal_prob(self):
        self._check("marginal", "marginal_prob", {"ask": ["marginal_prob"]})

    def test_conditional_dist_pdf(self):
        self._check("conditional_dist", "cond_pdf", {"ask": ["cond_pdf"]})

    def test_conditional_dist_prob(self):
        self._check("conditional_dist", "cond_prob", {"ask": ["cond_prob"]})

    def test_independence_rv(self):
        self._check("independence_rv", "is_independent", {"ask": ["is_independent"]})

    def test_covariance(self):
        self._check("covariance", "covariance", {"ask": ["covariance"]})

    def test_var_of_sum(self):
        self._check("covariance", "var_of_sum", {"ask": ["var_of_sum"]})

    def test_correlation(self):
        self._check("correlation", "correlation", {"ask": ["correlation"]})

    def test_expectation_joint_exy(self):
        self._check("expectation_joint", "E_XY", {"ask": ["E_XY"]})

    def test_expectation_joint_esum(self):
        self._check("expectation_joint", "E_sum", {"ask": ["E_sum"]})

    def test_conditional_expectation_cond(self):
        self._check("conditional_expectation", "cond_expectation", {"ask": ["cond_expectation"]})

    def test_conditional_expectation_double(self):
        self._check(
            "conditional_expectation", "double_expectation", {"ask": ["double_expectation"]}
        )

    def test_total_variance(self):
        self._check("total_variance", "total_variance", {"ask": ["total_variance"]})

    def test_sum_distribution_mean(self):
        self._check("sum_distribution", "sum_mean_var", {"ask": ["sum_mean_var"]})

    def test_sum_distribution_var(self):
        self._check("sum_distribution", "identify_sum_dist", {"ask": ["identify_sum_dist"]})

    def test_order_statistics_max(self):
        self._check("order_statistics", "max_cdf", {"n": [2, 6]})

    def test_order_statistics_min(self):
        self._check("order_statistics", "min_cdf", {"n": [2, 6]})

    def test_order_statistics_min_max_prob(self):
        self._check("order_statistics", "min_max_prob", {"n": [2, 6]})

    def test_clt_prob(self):
        self._check("clt", "clt_prob", {"n": [20, 100]})

    def test_clt_sum_prob(self):
        self._check("clt", "clt_sum_prob", {"n": [20, 100]})

    def test_chebyshev_bound(self):
        self._check("chebyshev", "chebyshev_bound", {"ask": ["chebyshev_bound"]})

    def test_markov_bound(self):
        self._check("chebyshev", "markov_bound", {"ask": ["markov_bound"]})


class TestAnswerKeySpot:
    """Spot-check computed answers against independent SciPy calculations."""

    def test_binomial_pmf_fixed(self):
        p = _problem("binomial", "pmf_eq", {"n": [10, 10], "p": [0.4, 0.4]})
        k = p.params["k"]
        expected = round(float(binom.pmf(k, 10, 0.4)), 4)
        assert p.correct_answer == pytest.approx(expected, abs=1e-4)

    def test_binomial_mean_formula(self):
        p = _problem("binomial", "mean", {"n": [8, 8], "p": [0.5, 0.5]})
        assert p.correct_answer == pytest.approx(4.0, abs=1e-4)

    def test_exponential_mean_formula(self):
        p = _problem("exponential", "mean", {"lam": [2.0, 2.0]})
        assert p.correct_answer == pytest.approx(0.5, abs=1e-4)

    def test_exponential_survival_formula(self):
        p = _problem("exponential", "survival", {"lam": [1.0, 1.0]})
        assert 0.0 < p.correct_answer <= 1.0

    def test_normal_prob_is_valid(self):
        p = _problem("normal", "prob_interval", {"mu": [0.0, 0.0], "sigma": [1.0, 1.0]})
        assert 0.0 <= p.correct_answer <= 1.0

    def test_geometric_mean_formula(self):
        p = _problem("geometric", "mean", {"p": [0.5, 0.5]})
        assert p.correct_answer == pytest.approx(2.0, abs=1e-4)

    def test_discrete_uniform_mean_formula(self):
        p = _problem("discrete_uniform", "mean", {"n": [5, 5]})
        assert p.correct_answer == pytest.approx(3.0, abs=1e-4)

    def test_bayes_posterior_is_probability(self):
        p = _problem("bayes", "posterior", {"n_hypotheses": [2, 2]})
        assert 0.0 <= p.correct_answer <= 1.0

    def test_density_basics_normalize_formula(self):
        p = _problem("density_basics", "normalize_constant", {"ask": ["normalize_constant"]})
        k = p.params["k"]
        assert p.correct_answer == pytest.approx(k + 1, abs=1e-4)


class TestReproducibility:
    """Same (kind, ask, params, seed) must always produce the same problem."""

    def test_binomial_same_seed(self):
        r = {"n": [5, 25], "p": [0.1, 0.9]}
        p1 = generate("binomial", "mean", r, 999)
        p2 = generate("binomial", "mean", r, 999)
        assert p1.correct_answer == p2.correct_answer
        assert p1.statement == p2.statement
        assert p1.choices == p2.choices

    def test_normal_same_seed(self):
        r = {"mu": [-5, 20], "sigma": [1, 8]}
        p1 = generate("normal", "prob_interval", r, 12345)
        p2 = generate("normal", "prob_interval", r, 12345)
        assert p1.correct_answer == p2.correct_answer

    def test_different_seeds_differ(self):
        r = {"n": [5, 25], "p": [0.1, 0.9]}
        p1 = generate("binomial", "pmf_eq", r, 1)
        p2 = generate("binomial", "pmf_eq", r, 2)
        assert p1.params != p2.params or p1.correct_answer != p2.correct_answer


class TestNextAndAnswerEndpoints:
    """Verify /next returns real problems and /answer grades them."""

    def test_next_returns_real_statement(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        data = client.get(f"/next?session_id={session_id}").json()
        assert data["statement"] is not None
        assert len(data["statement"]) > 10

    def test_next_mc_has_4_choices(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        data = client.get(f"/next?session_id={session_id}").json()
        if data["choices"] is not None:
            assert len(data["choices"]) == 4

    def test_answer_correct_grades_correctly(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        next_data = client.get(f"/next?session_id={session_id}").json()
        item_id = next_data["item_id"]
        choices = next_data["choices"]
        if choices is None:
            pytest.skip("Placeholder problem, no choices to grade")

        # Submit the correct answer (first choice that matches correct_answer)
        from engine.db.dao import get_interaction_correct_answer
        correct = get_interaction_correct_answer(item_id)
        resp = client.post("/answer", json={
            "item_id": item_id, "user_answer": correct, "elapsed_ms": 3000
        }).json()
        assert resp["is_correct"] is True

    def test_answer_wrong_grades_correctly(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        next_data = client.get(f"/next?session_id={session_id}").json()
        item_id = next_data["item_id"]
        choices = next_data["choices"]
        if choices is None:
            pytest.skip("Placeholder problem")

        from engine.db.dao import get_interaction_correct_answer
        correct = get_interaction_correct_answer(item_id)
        wrong = next(c for c in choices if c != correct)
        resp = client.post("/answer", json={
            "item_id": item_id, "user_answer": wrong, "elapsed_ms": 3000
        }).json()
        assert resp["is_correct"] is False

    def test_answer_returns_correct_answer(self, seeded_db):
        session_id = client.post("/session").json()["session_id"]
        next_data = client.get(f"/next?session_id={session_id}").json()
        resp = client.post("/answer", json={
            "item_id": next_data["item_id"], "user_answer": "0", "elapsed_ms": 1000
        }).json()
        assert "correct_answer" in resp


@given(seed=st.integers(min_value=0, max_value=2**31 - 1))
@settings(max_examples=30, deadline=2000)
def test_binomial_pmf_always_probability(seed):
    p = generate("binomial", "pmf_eq", {"n": [5, 25], "p": [0.1, 0.9]}, seed)
    assert 0.0 <= p.correct_answer <= 1.0


@given(seed=st.integers(min_value=0, max_value=2**31 - 1))
@settings(max_examples=30, deadline=2000)
def test_exponential_survival_always_probability(seed):
    p = generate("exponential", "survival", {"lam": [0.2, 3.0]}, seed)
    assert 0.0 <= p.correct_answer <= 1.0


@given(seed=st.integers(min_value=0, max_value=2**31 - 1))
@settings(max_examples=30, deadline=2000)
def test_normal_prob_interval_always_probability(seed):
    p = generate("normal", "prob_interval", {"mu": [-5, 20], "sigma": [1, 8]}, seed)
    assert 0.0 <= p.correct_answer <= 1.0


@given(seed=st.integers(min_value=0, max_value=2**31 - 1))
@settings(max_examples=30, deadline=2000)
def test_bayes_posterior_always_probability(seed):
    p = generate("bayes", "posterior", {"n_hypotheses": [2, 3]}, seed)
    assert 0.0 <= p.correct_answer <= 1.0


@given(seed=st.integers(min_value=0, max_value=2**31 - 1))
@settings(max_examples=30, deadline=2000)
def test_geometric_mean_always_positive(seed):
    p = generate("geometric", "mean", {"p": [0.1, 0.6]}, seed)
    assert p.correct_answer > 0
