from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
import json


BEHAVIORS = {"rational", "logit", "bounded_bayesian", "random"}
TECHNOLOGIES = {"hard", "rational", "exponential"}
RETURN_DISTRIBUTIONS = {"uniform", "lognormal", "gamma"}
THRESHOLD_DISTRIBUTIONS = {"uniform", "beta", "discrete"}


@dataclass(frozen=True)
class MarketConfig:
    seed: int = 8501
    n_sellers: int = 1000
    n_buyers: int = 1000
    periods: int = 1
    mode: str = "static"
    pi: float = 0.3
    cost: float = 0.41
    capacity: float = 0.8
    congestion_strength: float = 1.0
    technology: str = "rational"
    seller_distribution: str = "lognormal"
    seller_params: tuple[float, float] = (0.0, 0.2)
    buyer_distribution: str = "beta"
    buyer_params: tuple[float, float] = (2.0, 5.0)
    seller_behavior: str = "rational"
    buyer_behavior: str = "rational"
    seller_beta: float = 20.0
    buyer_beta: float = 20.0
    bounded_precision: float = 50.0
    smoothing: float = 0.35
    initial_x: float = 0.1

    def validate(self) -> None:
        if self.n_sellers < 1 or self.n_buyers < 1 or self.periods < 1:
            raise ValueError("agent counts and periods must be positive")
        if self.mode not in {"static", "adaptive"}:
            raise ValueError("mode must be static or adaptive")
        if not 0 < self.pi < 1 or self.cost < 0 or self.capacity <= 0:
            raise ValueError("invalid prior, cost, or capacity")
        if self.technology not in TECHNOLOGIES:
            raise ValueError("unsupported verification technology")
        if self.seller_distribution not in RETURN_DISTRIBUTIONS:
            raise ValueError("unsupported seller distribution")
        if self.buyer_distribution not in THRESHOLD_DISTRIBUTIONS:
            raise ValueError("unsupported buyer threshold distribution")
        if self.seller_behavior not in BEHAVIORS or self.buyer_behavior not in BEHAVIORS:
            raise ValueError("unsupported behavior class")
        if not 0 < self.smoothing <= 1 or not 0 <= self.initial_x <= 1:
            raise ValueError("invalid adaptive parameters")

    def to_dict(self) -> dict:
        return asdict(self)

    def fingerprint(self) -> str:
        payload = json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":"))
        return sha256(payload.encode()).hexdigest()[:16]
