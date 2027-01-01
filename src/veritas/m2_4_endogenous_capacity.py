"""Restricted additive M2.2 adaptive-capacity comparison, synthetic theory only.

Uniform seller returns [0,2], power buyer thresholds, rational audit, lambda=1.
No cost-incidence, delayed capacity, welfare, or empirical interpretation.
"""
from dataclasses import dataclass
from math import isfinite, ulp

from .m2_1_heterogeneous import UniformReturns, evidence_mass
from .m2_2_primitives import (
    EPS, PowerThresholds, effective_sale_probability, response_a, response_a_derivative,
)


def _finite(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite real scalar")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} must be a finite real scalar") from exc
    if not isfinite(number):
        raise ValueError(f"{name} must be a finite real scalar")
    return number


@dataclass(frozen=True)
class EndogenousCapacityBenchmark:
    pi: float
    A0: float
    kappa: float
    alpha: float
    cost: float

    def __post_init__(self):
        pi, A0, kappa, alpha, cost = (_finite(n, getattr(self, n)) for n in
                                      ('pi', 'A0', 'kappa', 'alpha', 'cost'))
        if not (0 < pi < 1 and A0 > 0 and kappa >= 0 and alpha > 0 and cost > 0):
            raise ValueError("require 0 < pi < 1, A0, alpha, cost > 0 and kappa >= 0")
        if not isfinite(A0 + kappa):
            raise ValueError("capacity at x=1 must be finite")

    @staticmethod
    def _state(x):
        x = _finite('x', x)
        if not 0 <= x <= 1:
            raise ValueError("state outside [0,1]")
        return x

    def capacity(self, x):
        """Contemporaneous A(x)=A0+kappa*M(x), not dynamic adjustment."""
        return self.A0 + self.kappa * evidence_mass(self.pi, self._state(x))

    def response(self, x):
        """Original response with contemporaneous adaptive capacity."""
        x = self._state(x)
        return response_a(x, self.cost, self.capacity(x), UniformReturns(0, 2),
                          PowerThresholds(self.alpha), pi=self.pi)

    def compare_interior(self, x, tolerance=1e-9):
        """Compare local discrete slopes at a shared interior equilibrium.

        Fixed capacity is anchored to adaptive capacity at the supplied x.
        Boundary/clipping and non-fixed points are rejected, and a margin at
        |T'|=1 within tolerance is inconclusive rather than declared stable.
        States, posteriors, sale probability and seller thresholds unresolved
        near numerical boundaries are refused conservatively. The margin is
        max(tolerance, 64 ulps at 1); this is not rigorous root certification.
        No root enumeration or nonlinear/global stability claim is made.
        """
        x, tolerance = self._state(x), _finite('tolerance', tolerance)
        if not 0 < x < 1 or not 0 < tolerance <= 1e-6:
            raise ValueError("interior state and tolerance in (0,1e-6] required")
        margin = max(tolerance, 64 * ulp(1.0))
        if min(x, 1-x) <= margin:
            raise ValueError("state too close to a boundary for an interior diagnostic")
        M = evidence_mass(self.pi, x)
        posterior = self.pi / M
        if not margin < posterior < 1-margin:
            raise ValueError("buyer posterior too close to a numerical boundary")
        A = self.capacity(x)
        if not isfinite(A):
            raise ValueError("capacity overflow")
        sellers, buyers = UniformReturns(0, 2), PowerThresholds(self.alpha)
        H = effective_sale_probability(x, A, buyers, pi=self.pi)
        if not isfinite(H) or H <= EPS + margin:
            raise ValueError("sale probability outside differentiable numerical domain")
        r = self.cost / H
        if not 2*margin < r < 2*(1-margin):
            raise ValueError("seller threshold is at or beyond a clipping boundary")
        residual = abs(self.response(x) - x)
        if residual > tolerance:
            raise ValueError("state is not a shared fixed point within tolerance")
        fixed = response_a_derivative(x, self.cost, A, sellers, buyers, pi=self.pi)
        reduction = r * .5 * self.kappa * (1-self.pi) / (A + M)
        adaptive = fixed - reduction
        if not all(isfinite(v) for v in (fixed, reduction, adaptive)):
            raise ValueError("nonfinite derivative")

        def stable(slope):
            margin = abs(slope) - 1
            return None if abs(margin) <= tolerance else margin < 0

        return {"x": x, "matched_capacity": A, "residual": residual,
                "fixed_slope": fixed, "adaptive_slope": adaptive,
                "signed_reduction": reduction,
                "fixed_stable": stable(fixed), "adaptive_stable": stable(adaptive)}
