"""M1 endogenous perfect and imperfect verification."""
from dataclasses import dataclass


def posterior(pi: float, x: float) -> float:
    den = pi + (1 - pi) * x
    return pi / den


def mixed_equilibrium(pi: float, loss: float, R: float, c: float, k: float):
    """Interior equilibrium when high types display, verified bad types are rejected."""
    if not (0 < c < R and 0 < k < loss): return None
    x = pi * k / ((1 - pi) * (loss - k))
    y = 1 - c / R
    if not (0 < x < 1 and 0 < y < 1): return None
    return {"x": x, "y": y, "mu": 1 - k / loss}


def imperfect_detection_verification(R: float, c: float, rho: float, fine: float = 0.0) -> float:
    """Audit rate making a low type indifferent: R-c-y*rho*(R+fine)=0."""
    if rho <= 0: return 1.0
    return min(1.0, max(0.0, (R - c) / (rho * (R + fine))))


def welfare(pi, g, loss, R, c, k, x, y, count_revenue_as_transfer=True):
    good = pi * g
    bad_loss = (1 - pi) * x * (1 - y) * loss
    resources = (1 - pi) * x * c + y * (pi + (1 - pi) * x) * k
    seller_rent = 0.0 if count_revenue_as_transfer else R * (pi + (1 - pi) * x * (1 - y))
    return good - bad_loss - resources + seller_rent
