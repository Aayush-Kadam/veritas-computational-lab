"""PAPER-0.2 comparative statics for cheap fabrication and audit capacity."""
from .m2_1_heterogeneous import audit_derivatives
from .m2_2_primitives import (
    demand_derivative, effective_sale_probability, response_a_derivative,
)
from .m2_3_tradeoff import master_components


def feedback_factor(map_slope):
    """Regular-equilibrium feedback factor 1/(1-T_x)."""
    if abs(1-map_slope) < 1e-12:
        return float("inf")
    return 1/(1-map_slope)


def cost_comparative_statics(x,c,A,sellers,buyers,pi=.3,lam=1.0,technology="rational"):
    """Exact c responses evaluated at an interior equilibrium x=T(x,c,A)."""
    z=master_components(x,c,A,sellers,buyers,pi,lam,technology)
    tx=response_a_derivative(x,c,A,sellers,buyers,pi,lam,technology)
    mult=feedback_factor(tx);EF=z["E_F"];EC=z["E_C"];EB=z["E_B"]
    tc=-x*EF/c
    dx_dc=tc*mult
    eps_xc=-EF*mult
    return {**z,"T_x":tx,"T_c":tc,"feedback_factor":mult,"dx_dc":dx_dc,
            "epsilon_xc":eps_xc,"epsilon_Dc":EB*EF*mult,
            "epsilon_sc":-EC*EF*mult,
            "response_ratio":EB/EC if EC>0 else float("inf")}


def capacity_comparative_statics(x,c,A,sellers,buyers,pi=.3,lam=1.0,technology="rational"):
    """Exact A responses at an interior equilibrium; A raises audit probability."""
    z=master_components(x,c,A,sellers,buyers,pi,lam,technology)
    q,_,qA,_=audit_derivatives(x,A,pi,lam,technology);s=1-q
    EA=A*qA/s
    tx=response_a_derivative(x,c,A,sellers,buyers,pi,lam,technology)
    mult=feedback_factor(tx);EF=z["E_F"];EC=z["E_C"];EB=z["E_B"]
    tA=-x*EF*EA/A
    eps_xA=-EF*EA*mult
    return {**z,"T_x":tx,"T_A":tA,"E_A":EA,"feedback_factor":mult,
            "dx_dA":tA*mult,"epsilon_xA":eps_xA,
            "epsilon_DA":-EB*eps_xA,
            "epsilon_sA":-EA+EC*eps_xA,
            "epsilon_sA_simplified":-EA*(1+EF*EB)*mult}


def total_demand_derivative(x,dx_dtheta,buyers,pi=.3):
    return demand_derivative(x,buyers,pi)*dx_dtheta
