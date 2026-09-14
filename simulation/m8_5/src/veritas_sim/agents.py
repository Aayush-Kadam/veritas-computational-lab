from __future__ import annotations

import numpy as np


def logistic(values: np.ndarray, beta: float) -> np.ndarray:
    scaled = np.clip(beta * values, -40, 40)
    return 1.0 / (1.0 + np.exp(-scaled))


def draw_returns(rng: np.random.Generator, name: str, params: tuple[float, float], n: int) -> np.ndarray:
    a, b = params
    if name == "uniform":
        return rng.uniform(a, b, n)
    if name == "lognormal":
        return rng.lognormal(a, b, n)
    if name == "gamma":
        return rng.gamma(a, b, n)
    raise ValueError(name)


def draw_thresholds(rng: np.random.Generator, name: str, params: tuple[float, float], n: int) -> np.ndarray:
    a, b = params
    if name == "uniform":
        return rng.uniform(0, 1, n)
    if name == "beta":
        return rng.beta(a, b, n)
    if name == "discrete":
        points = max(2, int(a))
        return rng.integers(0, points, n) / (points - 1)
    raise ValueError(name)


def seller_attempts(rng: np.random.Generator, utility: np.ndarray, behavior: str, beta: float) -> np.ndarray:
    if behavior in {"rational", "bounded_bayesian"}:
        return utility >= 0
    if behavior == "logit":
        return rng.random(len(utility)) < logistic(utility, beta)
    if behavior == "random":
        return rng.random(len(utility)) < 0.5
    raise ValueError(behavior)


def buyer_purchases(
    rng: np.random.Generator,
    posterior: float,
    thresholds: np.ndarray,
    behavior: str,
    beta: float,
    precision: float,
) -> np.ndarray:
    perceived = posterior
    if behavior == "bounded_bayesian":
        concentration = max(2.0, precision)
        perceived = rng.beta(max(1e-6, posterior * concentration), max(1e-6, (1 - posterior) * concentration))
    surplus = perceived - thresholds
    if behavior in {"rational", "bounded_bayesian"}:
        return surplus >= 0
    if behavior == "logit":
        return rng.random(len(thresholds)) < logistic(surplus, beta)
    if behavior == "random":
        return rng.random(len(thresholds)) < 0.5
    raise ValueError(behavior)
