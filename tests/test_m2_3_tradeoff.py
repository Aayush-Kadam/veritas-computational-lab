import pytest
from veritas.m2_1_heterogeneous import LognormalReturns,posterior
from veritas.m2_2_primitives import *
from veritas.m2_3_tradeoff import *

S=LognormalReturns(0,.2);B=IntegerBetaThresholds(2,5)

def test_posterior_elasticity_exact():
    for x in (.1,.5,1):assert posterior_elasticity(.3,x)==pytest.approx(1-posterior(.3,x))

def test_posterior_elasticity_bounds():
    assert posterior_elasticity(.3,0)==0
    assert posterior_elasticity(.3,1)==pytest.approx(.7)

def test_demand_elasticity_decomposition():
    x=.4
    assert buyer_discipline_elasticity(x,B)==pytest.approx(credibility_demand_elasticity(x,B)*posterior_elasticity(.3,x))

def test_h_log_decomposition():
    x=.4;h=1e-6
    fd=(effective_sale_probability(x+h,.8,B)-effective_sale_probability(x-h,.8,B))/(2*h)/effective_sale_probability(x,.8,B)
    assert h_log_derivative(x,.8,B)==pytest.approx(fd,rel=2e-5)

def test_master_equilibrium_slope():
    es=equilibria_a(.41,.8,S,B,grid=8001)
    assert len(es)==3
    for e in es:
        z=master_components(e["x"],.41,.8,S,B)
        assert z["master_slope"]==pytest.approx(e["slope"],rel=2e-6)

def test_seller_entry_derivative():
    x=.37;c=.41;A=.8;h=1e-6
    def entry(y):
        H=effective_sale_probability(y,A,B)
        return 1-S.cdf(c/H)
    finite_difference=(entry(x+h)-entry(x-h))/(2*h)
    H=effective_sale_probability(x,A,B);r=c/H
    implied=r*S.pdf(r)*h_log_derivative(x,A,B)
    assert finite_difference==pytest.approx(implied,rel=2e-5)

def test_multiplicity_requires_net_positive_at_middle_root():
    mid=equilibria_a(.41,.8,S,B,grid=8001)[1]
    z=master_components(mid["x"],.41,.8,S,B)
    assert z["E_C"]>z["E_B"] and z["master_slope"]>1

def test_strong_discipline_unique_benchmark():
    U=PowerThresholds(1)
    assert all(h_log_derivative(x,.8,U)<0 for x in (.05,.3,.7,1))
    assert len(equilibria_a(.3,.8,S,U))==1

def test_integrated_equilibrium_pair_bound():
    es=equilibria_a(.41,.8,S,B,grid=8001)
    z=equilibrium_pair_metrics(es[0]["x"],es[-1]["x"],.8,B)
    assert z["bound_slack"]>0 and demand_loss_bound_holds(es[0]["x"],es[-1]["x"],.8,B)

def test_stable_branch_demand_and_welfare():
    lo,_,hi=equilibria_a(.41,.8,S,B,grid=8001)
    assert lo["stable"] and hi["stable"] and lo["demand"]>hi["demand"]
    assert trade_welfare(lo["x"],.41,.8,B)>trade_welfare(hi["x"],.41,.8,B)

def test_continuation_residuals():
    for c in (.408,.41,.414):
        assert max(e["residual"] for e in equilibria_a(c,.8,S,B,grid=8001))<1e-8
