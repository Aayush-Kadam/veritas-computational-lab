import math
import pytest
from veritas.m2_1_heterogeneous import *

D=LognormalReturns(0,.55)

def test_response_bounds():
    assert all(0<=response(x,.3,.2,D)<=1 for x in (0,.2,.8,1))

def test_analytic_derivative():
    x=.43; h=1e-6
    fd=(response(x+h,.3,.2,D)-response(x-h,.3,.2,D))/(2*h)
    assert response_derivative(x,.3,.2,D)==pytest.approx(fd,rel=2e-5)

def test_strategic_complementarity(): assert response_derivative(.4,.3,.2,D)>0

def test_no_congestion_no_complementarity(): assert response_derivative(.4,.3,.4,D,technology="constant")==0

def test_existence(): assert equilibria(.3,.2,D)

def test_known_unique_benchmark(): assert len(equilibria(.7,2,D))==1

def test_known_multiple_latent_benchmark():
    es=equilibria(.6195,.4,LognormalReturns(0,.2),grid=8001)
    assert len(es)==3 and [e["stable"] for e in es]==[True,False,True]

def test_stability_classification():
    for e in equilibria(.3,.2,D): assert e["stable"]==(abs(e["slope"])<1)

def test_boundary_root_catalogue():
    assert catalogue_roots(lambda x:x,lambda x:1)==[0]
    assert catalogue_roots(lambda x:x-1,lambda x:1)==[1]

def test_tangent_root_catalogue():
    roots=catalogue_roots(lambda x:(x-.4)**2,lambda x:2*(x-.4),grid=1001)
    assert roots==pytest.approx([.4])

def test_c_limits():
    assert response(.5,0,.2,D)==pytest.approx(1)
    assert response(.5,1e6,.2,D)==pytest.approx(0)

def test_capacity_limit(): assert response(.5,.3,1e8,D)<1e-8

def test_homogeneous_limit():
    H=DegenerateReturns(1)
    q=audit_probability(.4,.2)
    assert response(.4,.5,.2,H)==float((1-q)*1>=.5)

def test_continuation_residuals():
    out=continuation([.2,.3,.4],"c",c=.3,A=.2,distribution=D)
    assert out and max(z["residual"] for z in out)<1e-8

def test_social_optimum_is_feasible():
    so=social_optimum(.3,.2,grid=1001)
    assert 0<=so["x"]<=1 and math.isfinite(so["welfare"])

def test_externality_and_fee():
    mec=verification_mec(.5,.2,loss=2,k=0)
    assert mec>0 and pigouvian_fee(.5,.2,loss=2,k=0)==pytest.approx(mec)
    assert response(.5,.3,.2,D,fee=mec)<response(.5,.3,.2,D)

def test_audit_derivative_signs():
    for tech in ("hard","rational","exponential"):
        q,qx,qA,_=audit_derivatives(.8,.1,technology=tech)
        assert 0<q<=1 and qx<=0 and qA>=0

def test_bayesian_buyer_eliminates_low_trust_equilibria():
    d=LognormalReturns(0,.2); xt=trust_threshold(.3,2,2)
    latent=equilibria(.6195,.4,d,grid=8001)
    assert any(e["x"]>xt for e in latent)
    full=bayesian_equilibria(.6195,.4,d,grid=8001)
    assert full and all(e["x"]<=xt+1e-8 for e in full)
    assert not any(e["stable"] and e["x"]>=xt for e in full)

def test_rejection_makes_positive_cost_entry_unprofitable():
    assert buyer_aware_response(.9,.3,.2,D,g=2,loss=2)==0
