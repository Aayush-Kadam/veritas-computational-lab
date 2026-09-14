"""M2.3 elasticity decomposition and equilibrium-pair demand-loss bounds."""
from math import log
from .m2_1_heterogeneous import audit_derivatives,audit_probability,evidence_mass,posterior
from .m2_2_primitives import demand,demand_derivative,effective_sale_probability,response_a_derivative

EPS=1e-12

def posterior_elasticity(pi,x):
    """-x*mu_x/mu = (1-pi)x/[pi+(1-pi)x] = 1-mu."""
    return (1-pi)*x/evidence_mass(pi,x)

def credibility_demand_elasticity(x,buyers,pi=.3):
    mu=posterior(pi,x);G=buyers.cdf(mu)
    return float("inf") if G<=EPS else mu*buyers.pdf(mu)/G

def buyer_discipline_elasticity(x,buyers,pi=.3):
    D=demand(x,buyers,pi)
    return float("inf") if D<=EPS else -x*demand_derivative(x,buyers,pi)/D

def congestion_elasticity(x,A,pi=.3,lam=1.0,technology="rational"):
    q,qx,_,_=audit_derivatives(x,A,pi,lam,technology);s=1-q
    return float("inf") if s<=EPS else x*(-qx)/s

def seller_participation_elasticity(r,sellers):
    survival=1-sellers.cdf(r)
    return float("inf") if survival<=EPS else r*sellers.pdf(r)/survival

def master_components(x,c,A,sellers,buyers,pi=.3,lam=1.0,technology="rational"):
    H=effective_sale_probability(x,A,buyers,pi,lam,technology)
    r=float("inf") if H<=EPS else c/H
    EC=congestion_elasticity(x,A,pi,lam,technology)
    EG=credibility_demand_elasticity(x,buyers,pi)
    Emu=posterior_elasticity(pi,x)
    EB=buyer_discipline_elasticity(x,buyers,pi)
    EF=seller_participation_elasticity(r,sellers)
    return {"r":r,"E_C":EC,"E_G":EG,"E_mu":Emu,"E_B":EB,"E_F":EF,"master_slope":EF*(EC-EB)}

def h_log_derivative(x,A,buyers,pi=.3,lam=1.0,technology="rational"):
    if x<=EPS:
        # Semi-elasticities, not x-elasticities, remain well defined at zero.
        q,qx,_,_=audit_derivatives(x,A,pi,lam,technology);D=demand(x,buyers,pi)
        return (-qx)/(1-q)+demand_derivative(x,buyers,pi)/D
    return (congestion_elasticity(x,A,pi,lam,technology)-buyer_discipline_elasticity(x,buyers,pi))/x

def equilibrium_pair_metrics(x_low,x_high,A,buyers,pi=.3,lam=1.0,technology="rational"):
    if not 0<=x_low<x_high<=1:raise ValueError("ordered unit-interval pair required")
    DL=demand(x_low,buyers,pi);DH=demand(x_high,buyers,pi)
    sL=1-audit_probability(x_low,A,pi,lam,technology);sH=1-audit_probability(x_high,A,pi,lam,technology)
    log_loss=float("inf") if DH<=EPS else log(DL/DH)
    log_gain=float("inf") if sL<=EPS else log(sH/sL)
    return {"D_L":DL,"D_H":DH,"mu_L":posterior(pi,x_low),"mu_H":posterior(pi,x_high),
            "absolute_demand_loss":DL-DH,"relative_demand_loss":1-DH/DL,
            "log_demand_loss":log_loss,"log_survival_gain":log_gain,
            "bound_slack":log_gain-log_loss}

def demand_loss_bound_holds(x_low,x_high,A,buyers,pi=.3,lam=1.0,technology="rational",tol=1e-10):
    z=equilibrium_pair_metrics(x_low,x_high,A,buyers,pi,lam,technology)
    return z["log_demand_loss"]<=z["log_survival_gain"]+tol

def trade_welfare(x,c,A,buyers,pi=.3,lam=1.0,technology="rational",g=2.0,loss=2.0,k=.1):
    q=audit_probability(x,A,pi,lam,technology);M=evidence_mass(pi,x);D=demand(x,buyers,pi)
    # Audited high quality is revealed and trades; unaudited evidence trades with D.
    good=pi*g*(q+(1-q)*D)
    bad=(1-pi)*x*(1-q)*D*loss
    fabrication=(1-pi)*x*c
    verification=k*q*M
    return good-bad-fabrication-verification
