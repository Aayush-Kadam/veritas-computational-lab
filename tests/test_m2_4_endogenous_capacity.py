import math
import pytest

from veritas.m2_1_heterogeneous import UniformReturns
from veritas.m2_2_primitives import PowerThresholds, response_a
from veritas.m2_4_endogenous_capacity import EndogenousCapacityBenchmark


@pytest.mark.parametrize('args,x,fixed,adaptive', [
    ((.2,.05,2,.25,.5), .12423141940962762, 1.0162103106622236, -.46163785559381854),
    ((.2,.05,1,.75,.5), .18635566323922043, -.4038522901313056, -1.2738634990679802),
])
def test_opposite_stability_transitions(args, x, fixed, adaptive):
    m = EndogenousCapacityBenchmark(*args)
    row = m.compare_interior(x)
    assert row['fixed_slope'] == pytest.approx(fixed)
    assert row['adaptive_slope'] == pytest.approx(adaptive)
    assert row['fixed_stable'] != row['adaptive_stable']
    assert row['signed_reduction'] >= 0
    h = 1e-6
    assert row['adaptive_slope'] == pytest.approx((m.response(x+h)-m.response(x-h))/(2*h), rel=1e-7)
    assert m.response(x) == pytest.approx(response_a(x,args[-1],row['matched_capacity'],
                                                     UniformReturns(0,2),PowerThresholds(args[3]),pi=args[0]))


def test_zero_feedback_exact_identity():
    # Construct c so x is exactly a common equilibrium.
    pi, A0, alpha, x = .3,.4,.8,.25
    M = pi+(1-pi)*x
    cost = 2*(1-x)*M/(A0+M)*(pi/M)**alpha
    m=EndogenousCapacityBenchmark(pi,A0,0,alpha,cost)
    row=m.compare_interior(x)
    assert row['signed_reduction'] == 0
    assert row['adaptive_slope'] == row['fixed_slope']
    assert row['adaptive_stable'] == row['fixed_stable']


def test_marginal_flip_inconclusive():
    # With zero adaptive capacity feedback and A0=.25, pi=.25, x=.5,
    # derivative = (1-x)*(1-pi)/M*(A0/(A0+M)-alpha). Choose exactly -1.
    pi,A0,x=.25,.25,.5
    M=pi+(1-pi)*x
    alpha=A0/(A0+M)+M/((1-x)*(1-pi))
    cost=2*(1-x)*M/(A0+M)*(pi/M)**alpha
    row=EndogenousCapacityBenchmark(pi,A0,0,alpha,cost).compare_interior(x)
    assert row['fixed_slope'] == pytest.approx(-1)
    assert row['fixed_stable'] is None and row['adaptive_stable'] is None


@pytest.mark.parametrize('args', [(0,.1,0,1,.1),(1,.1,0,1,.1),(.3,0,0,1,.1),
                                 (.3,.1,-1,1,.1),(.3,.1,0,0,.1),(.3,.1,0,1,0),
                                 (.3,float('nan'),0,1,.1),(.3,.1,math.inf,1,.1),
                                 (.3,1e308,1e308,1,.1),(True,.1,0,1,.1)])
def test_invalid_parameters(args):
    with pytest.raises(ValueError):
        EndogenousCapacityBenchmark(*args)


@pytest.mark.parametrize('x', [-1,1.01,float('nan'),math.inf,True])
def test_invalid_state(x):
    with pytest.raises(ValueError):
        EndogenousCapacityBenchmark(.3,.2,1,.5,.2).response(x)


@pytest.mark.parametrize('x,tol', [(0,1e-9),(1,1e-9),(.25,0),(.25,1),(.25,math.inf),(.25,1e-9)])
def test_diagnostics_refuse_nonsmooth_and_nonroot(x,tol):
    with pytest.raises(ValueError):
        EndogenousCapacityBenchmark(.3,.2,1,.5,10).compare_interior(x,tol)


def test_valid_smooth_but_nonfixed_rejected():
    model = EndogenousCapacityBenchmark(.3,.2,1,.5,.2)
    assert 0 < model.response(.1) < 1
    assert abs(model.response(.1)-.1) > 1e-6
    with pytest.raises(ValueError, match="not a shared fixed point"):
        model.compare_interior(.1)


def test_reject_excessive_tolerance_and_nonrepresentable_scalar():
    model=EndogenousCapacityBenchmark(.2,.05,2,.25,.5)
    with pytest.raises(ValueError):
        model.compare_interior(.12423141940962762, .01)
    with pytest.raises(ValueError):
        EndogenousCapacityBenchmark(.3,10**999,0,1,.1)


@pytest.mark.parametrize("args,x,tolerance,match",[
    ((.5,.25,0,10,1.333333333333333),1e-16,1e-9,"state too close"),
    ((.5,.25,0,10,1.333333333333333),1e-16,1e-20,"state too close"),
    ((.5,.25,0,1,1e-12),1-1e-13,1e-9,"state too close"),
    ((math.nextafter(1.,0.),.25,0,1e17,.2),.25,1e-9,"buyer posterior"),
    ((1e-15,.25,0,.25,.2),.25,1e-9,"buyer posterior"),
    ((.5,1e10,0,1,1e-10),.25,1e-9,"sale probability"),
])
def test_refuse_unresolved_numerical_boundaries(args,x,tolerance,match):
    with pytest.raises(ValueError,match=match):
        EndogenousCapacityBenchmark(*args).compare_interior(x,tolerance)


@pytest.mark.parametrize("scale",[2-1e-10,1e-10])
def test_refuse_seller_threshold_near_clipping(scale):
    from veritas.m2_2_primitives import effective_sale_probability
    pi,A0,kappa,alpha,x=.3,.4,0,.8,.25
    H=effective_sale_probability(x,A0,PowerThresholds(alpha),pi=pi)
    model=EndogenousCapacityBenchmark(pi,A0,kappa,alpha,H*scale)
    with pytest.raises(ValueError,match="seller threshold"):
        model.compare_interior(x)
