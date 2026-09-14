from dataclasses import dataclass, asdict
from .parameters import Parameters
from .m2_congestion import hard_cap_q, trusted


@dataclass(frozen=True)
class EquilibriumResult:
    model: str
    parameters: dict
    equilibrium_type: str
    fake_rate: float
    audit_probability: float
    trade_rate: float
    welfare: float
    stability: str
    diagnostics: tuple[str,...] = ()


def evaluate_congestion(p: Parameters, x: float) -> EquilibriumResult:
    q=hard_cap_q(p.pi,x,p.A)
    trust=trusted(p.pi,x,p.g,p.loss)
    trade=p.pi+(1-p.pi)*x*(1-q) if trust else p.pi*q
    welfare=p.pi*p.g-(1-p.pi)*x*(1-q)*p.loss-(1-p.pi)*x*p.c-q*(p.pi+(1-p.pi)*x)*p.k
    return EquilibriumResult("m2",asdict(p),"trust" if trust else "skepticism",x,q,trade,welfare,"not assessed")
