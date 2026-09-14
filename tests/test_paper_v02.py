import pytest
from veritas.m2_1_heterogeneous import LognormalReturns, audit_probability
from veritas.m2_2_primitives import IntegerBetaThresholds, demand, equilibria_a, response_a
from veritas.paper_v02 import cost_comparative_statics, capacity_comparative_statics


S=LognormalReturns(0,.2);B=IntegerBetaThresholds(2,5);A=.8;c=.41


def roots(cost=c,capacity=A):
    return equilibria_a(cost,capacity,S,B,grid=8001)


def test_cost_partial_holds_x_fixed():
    x=roots()[0]["x"];h=1e-6
    fd=(response_a(x,c+h,A,S,B)-response_a(x,c-h,A,S,B))/(2*h)
    assert fd==pytest.approx(cost_comparative_statics(x,c,A,S,B)["T_c"],rel=2e-5)


@pytest.mark.parametrize("index",[0,2])
def test_equilibrium_cost_derivative(index):
    x=roots()[index]["x"];h=1e-5
    xm=min(roots(c-h),key=lambda e:abs(e["x"]-x))["x"]
    xp=min(roots(c+h),key=lambda e:abs(e["x"]-x))["x"]
    fd=(xp-xm)/(2*h)
    assert fd==pytest.approx(cost_comparative_statics(x,c,A,S,B)["dx_dc"],rel=2e-3)


def test_demand_and_survival_cost_elasticities():
    x=roots()[2]["x"];h=1e-5
    xm=min(roots(c-h),key=lambda e:abs(e["x"]-x))["x"]
    xp=min(roots(c+h),key=lambda e:abs(e["x"]-x))["x"]
    epsD=(demand(xp,B)-demand(xm,B))/(2*h)*c/demand(x,B)
    sm=1-audit_probability(xm,A);sp=1-audit_probability(xp,A);s=1-audit_probability(x,A)
    epss=(sp-sm)/(2*h)*c/s
    z=cost_comparative_statics(x,c,A,S,B)
    assert epsD==pytest.approx(z["epsilon_Dc"],rel=3e-3)
    assert epss==pytest.approx(z["epsilon_sc"],rel=3e-3)
    assert z["epsilon_Dc"]/(-z["epsilon_sc"])==pytest.approx(z["response_ratio"])


def test_stable_branches_cheaper_cost_raises_entry():
    for e in (roots()[0],roots()[2]):
        z=cost_comparative_statics(e["x"],c,A,S,B)
        assert abs(e["slope"])<1 and z["dx_dc"]<0 and z["epsilon_Dc"]>0 and z["epsilon_sc"]<0


def test_capacity_partial_and_equilibrium_response():
    x=roots()[2]["x"];h=1e-5
    fdT=(response_a(x,c,A+h,S,B)-response_a(x,c,A-h,S,B))/(2*h)
    z=capacity_comparative_statics(x,c,A,S,B)
    assert fdT==pytest.approx(z["T_A"],rel=2e-5)
    xm=min(roots(capacity=A-h),key=lambda e:abs(e["x"]-x))["x"]
    xp=min(roots(capacity=A+h),key=lambda e:abs(e["x"]-x))["x"]
    assert (xp-xm)/(2*h)==pytest.approx(z["dx_dA"],rel=3e-3)
    assert z["epsilon_sA"]==pytest.approx(z["epsilon_sA_simplified"])


def test_feedback_grows_near_lower_fold():
    far=roots(.41)[0];near=roots(.4078)[0]
    assert cost_comparative_statics(near["x"],.4078,A,S,B)["feedback_factor"] > cost_comparative_statics(far["x"],.41,A,S,B)["feedback_factor"]
