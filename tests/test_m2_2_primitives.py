import pytest
from veritas.m2_1_heterogeneous import LognormalReturns, GammaReturns
from veritas.m2_2_primitives import *

S=LognormalReturns(0,.3)

def test_posterior_and_demand_fall():
    B=PowerThresholds(1)
    assert posterior_derivative(.3,.4)<0 and demand_derivative(.4,B)<0

def test_beta_cdf_pdf():
    B=IntegerBetaThresholds(2,2)
    assert B.cdf(.5)==pytest.approx(.5) and B.pdf(.5)==pytest.approx(1.5)

def test_force_decomposition_identity():
    B=PowerThresholds(.5);x=.4;A=.2
    z=force_decomposition(x,A,B)
    assert effective_sale_derivative(x,A,B)==pytest.approx(z["net"])

def test_response_derivative_matches_finite_difference():
    B=PowerThresholds(.5);x=.4;h=1e-6
    fd=(response_a(x+h,.2,.2,S,B)-response_a(x-h,.2,.2,S,B))/(2*h)
    assert response_a_derivative(x,.2,.2,S,B)==pytest.approx(fd,rel=3e-5,abs=1e-8)

def test_complementarity_iff_net_force_positive():
    for B in [PowerThresholds(.5),PowerThresholds(1),IntegerBetaThresholds(2,2)]:
        net=force_decomposition(.4,.2,B)["net"]
        slope=response_a_derivative(.4,.2,.2,S,B)
        assert (slope>0)==(net>0)

def test_uniform_rational_discipline_dominates():
    B=PowerThresholds(1)
    assert all(effective_sale_derivative(x,.2,B)<0 for x in (.1,.5,.9))

def test_model_a_existence_and_residual():
    es=equilibria_a(.15,.2,S,PowerThresholds(.5))
    assert es and max(e["residual"] for e in es)<1e-8

def test_demand_remains_positive_without_naivete():
    B=IntegerBetaThresholds(2,5)
    assert demand(1,B)>0

def test_model_b_zero_demand_floor_is_tautological():
    B=PowerThresholds(1)
    assert response_b(1,.3,.31,.2,S,B)==1
    assert response_b(1,.3,.29,1e12,S,B)<1

def test_model_b_collapses_to_model_a_at_zero_benefit():
    B=PowerThresholds(.5)
    assert response_b(.4,.3,0,.2,S,B)==pytest.approx(response_a(.4,.3,.2,S,B))
