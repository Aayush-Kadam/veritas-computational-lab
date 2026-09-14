import pytest

from veritas.m2_1_heterogeneous import LognormalReturns, posterior
from veritas.m2_2_primitives import IntegerBetaThresholds, demand, equilibria_a, seller_threshold_a
from veritas.m2_3_tradeoff import demand_loss_bound_holds, master_components
from veritas.paper_v02 import cost_comparative_statics
from veritas_sim import MarketConfig, run_market


def test_reproducible_outcomes_excluding_wall_clock():
    config = MarketConfig(seed=7, n_sellers=500, n_buyers=500, periods=3)
    a, b = run_market(config), run_market(config)
    assert a.run_id == b.run_id
    assert a.periods == b.periods
    assert a.summary == b.summary


@pytest.mark.parametrize("technology", ["hard", "rational", "exponential"])
@pytest.mark.parametrize("behavior", ["rational", "logit", "bounded_bayesian", "random"])
def test_supported_technologies_and_behaviors(technology, behavior):
    result = run_market(MarketConfig(
        seed=9, n_sellers=100, n_buyers=100, technology=technology,
        seller_behavior=behavior, buyer_behavior=behavior,
    ))
    assert 0 <= result.summary["x"] <= 1
    assert 0 <= result.summary["s"] <= 1
    assert 0 <= result.summary["D"] <= 1


def test_posterior_formula_matches_finite_population_limit():
    result = run_market(MarketConfig(seed=91, n_sellers=100_000, n_buyers=100_000))
    row = result.periods[0]
    assert row["expected_mu"] == pytest.approx(posterior(.3, row["environment_x"]))
    assert row["mu"] == pytest.approx(row["expected_mu"], abs=.015)


def test_master_identity_and_known_multiplicity_oracle():
    sellers, buyers = LognormalReturns(0, .2), IntegerBetaThresholds(2, 5)
    roots = equilibria_a(.41, .8, sellers, buyers, grid=8001)
    assert len(roots) == 3
    for root in roots:
        parts = master_components(root["x"], .41, .8, sellers, buyers)
        assert parts["master_slope"] == pytest.approx(parts["E_F"] * (parts["E_C"] - parts["E_B"]))
    assert demand_loss_bound_holds(roots[0]["x"], roots[-1]["x"], .8, buyers)


def test_demand_mapping_and_participation_threshold_oracles():
    sellers, buyers = LognormalReturns(0, .2), IntegerBetaThresholds(2, 5)
    x = .4
    assert demand(x, buyers) == pytest.approx(buyers.cdf(posterior(.3, x)))
    threshold = seller_threshold_a(x, .41, .8, buyers)
    assert 1 - sellers.cdf(threshold) >= 0


def test_fabrication_cost_signs_and_stable_sharpness_benchmark():
    sellers, buyers = LognormalReturns(0, .2), IntegerBetaThresholds(2, 5)
    roots = equilibria_a(.41, .8, sellers, buyers, grid=8001)
    stable = [root for root in roots if root["stable"]]
    assert len(stable) == 2
    for root in stable:
        statics = cost_comparative_statics(root["x"], .41, .8, sellers, buyers)
        assert statics["dx_dc"] < 0
        assert statics["epsilon_Dc"] > 0
        assert statics["epsilon_sc"] < 0


def test_strong_bayesian_discipline_selects_unique_static_environment():
    result = run_market(MarketConfig(
        seed=11, buyer_distribution="uniform", buyer_params=(1, 1),
        n_sellers=1000, n_buyers=1000,
    ))
    assert result.summary["T_x"] < 0


def test_adaptive_is_not_mislabeled_equilibrium():
    result = run_market(MarketConfig(mode="adaptive", periods=2, initial_x=.9))
    assert result.configuration["mode"] == "adaptive"
    assert all("environment_x" in row for row in result.periods)
