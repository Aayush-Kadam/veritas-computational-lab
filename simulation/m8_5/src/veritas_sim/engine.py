from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from functools import lru_cache
from math import isfinite

import numpy as np

from veritas.m2_1_heterogeneous import GammaReturns, LognormalReturns, UniformReturns, audit_probability, posterior
from veritas.m2_2_primitives import IntegerBetaThresholds, PowerThresholds, demand, equilibria_a
from veritas.m2_3_tradeoff import master_components, trade_welfare

from .agents import buyer_purchases, draw_returns, draw_thresholds, seller_attempts
from .config import MarketConfig
from .verification import verify_claims


@dataclass
class MarketResult:
    model_version: str
    run_id: str
    generated_at_utc: str
    seed: int
    configuration: dict
    periods: list[dict]
    summary: dict

    def to_dict(self) -> dict:
        return asdict(self)


def analytical_distributions(config: MarketConfig):
    a, b = config.seller_params
    sellers = {
        "uniform": lambda: UniformReturns(a, b),
        "lognormal": lambda: LognormalReturns(a, b),
        "gamma": lambda: GammaReturns(int(a), b),
    }[config.seller_distribution]()
    if config.buyer_distribution == "uniform":
        buyers = PowerThresholds(1)
    elif config.buyer_distribution == "beta":
        buyers = IntegerBetaThresholds(int(config.buyer_params[0]), int(config.buyer_params[1]))
    else:
        buyers = PowerThresholds(1)
    return sellers, buyers


@lru_cache(maxsize=4096)
def _equilibrium_cached(
    cost, capacity, seller_distribution, seller_params, buyer_distribution,
    buyer_params, pi, congestion_strength, technology, initial_x,
) -> float:
    config = MarketConfig(
        cost=cost, capacity=capacity, seller_distribution=seller_distribution,
        seller_params=seller_params, buyer_distribution=buyer_distribution,
        buyer_params=buyer_params, pi=pi, congestion_strength=congestion_strength,
        technology=technology, initial_x=initial_x,
    )
    sellers, buyers = analytical_distributions(config)
    roots = equilibria_a(
        config.cost, config.capacity, sellers, buyers, config.pi,
        config.congestion_strength, config.technology, grid=2001,
    )
    if not roots:
        return config.initial_x
    return min(roots, key=lambda row: abs(row["x"] - config.initial_x))["x"]


def _equilibrium_environment(config: MarketConfig) -> float:
    return _equilibrium_cached(
        config.cost, config.capacity, config.seller_distribution,
        config.seller_params, config.buyer_distribution, config.buyer_params,
        config.pi, config.congestion_strength, config.technology, config.initial_x,
    )


def run_market(config: MarketConfig) -> MarketResult:
    config.validate()
    rng = np.random.default_rng(config.seed)
    sellers_dist, buyers_dist = analytical_distributions(config)
    environment_x = _equilibrium_environment(config) if config.mode == "static" else config.initial_x
    rows: list[dict] = []
    for period in range(1, config.periods + 1):
        qualities = rng.random(config.n_sellers) < config.pi
        low = ~qualities
        returns = draw_returns(rng, config.seller_distribution, config.seller_params, config.n_sellers)
        q_expected = audit_probability(
            environment_x, config.capacity, config.pi, config.congestion_strength, config.technology
        )
        mu_expected = posterior(config.pi, environment_x)
        theoretical_demand = demand(environment_x, buyers_dist, config.pi)
        utility = returns * (1 - q_expected) * theoretical_demand - config.cost
        attempts = np.zeros(config.n_sellers, dtype=bool)
        attempts[low] = seller_attempts(
            rng, utility[low], config.seller_behavior, config.seller_beta
        )
        surviving_deception, audited, verification = verify_claims(
            rng, qualities, attempts, capacity=config.capacity, pi=config.pi,
            x_environment=environment_x, strength=config.congestion_strength,
            technology=config.technology,
        )
        unverified_display = (qualities | attempts) & (~audited)
        observed_mu = qualities[unverified_display].mean() if unverified_display.any() else config.pi
        thresholds = draw_thresholds(rng, config.buyer_distribution, config.buyer_params, config.n_buyers)
        purchases = buyer_purchases(
            rng, float(observed_mu), thresholds, config.buyer_behavior,
            config.buyer_beta, config.bounded_precision,
        )
        x = float(attempts[low].mean()) if low.any() else 0.0
        s = float(surviving_deception[attempts].mean()) if attempts.any() else 0.0
        D = float(purchases.mean())
        components = master_components(
            max(1e-9, min(1, environment_x)), config.cost, config.capacity,
            sellers_dist, buyers_dist, config.pi, config.congestion_strength, config.technology,
        )
        rows.append({
            "period": period, "environment_x": environment_x, "x": x, "s": s,
            "D": D, "mu": float(observed_mu), "expected_mu": mu_expected,
            "E_F": components["E_F"], "E_C": components["E_C"],
            "E_B": components["E_B"], "T_x": components["master_slope"],
            "Delta": (float("inf") if abs(1-components["master_slope"]) < 1e-12
                      else 1/(1-components["master_slope"])),
            "welfare": trade_welfare(environment_x, config.cost, config.capacity,
                                      buyers_dist, config.pi, config.congestion_strength,
                                      config.technology),
            **verification,
        })
        if config.mode == "adaptive":
            environment_x = (1-config.smoothing)*environment_x + config.smoothing*x
    finite = lambda values: [v for v in values if isfinite(v)]
    summary = {}
    for key in ("x", "s", "D", "mu", "E_F", "E_C", "E_B", "T_x", "Delta", "welfare", "capacity_utilization"):
        values = finite([row[key] for row in rows])
        summary[key] = float(np.mean(values)) if values else float("nan")
    summary["converged"] = bool(config.mode == "static" or abs(rows[-1]["x"] - rows[-1]["environment_x"]) < 0.03)
    return MarketResult(
        model_version="m8.5-0.1.0", run_id=config.fingerprint(),
        generated_at_utc=datetime.now(timezone.utc).isoformat(), seed=config.seed,
        configuration=config.to_dict(), periods=rows, summary=summary,
    )
