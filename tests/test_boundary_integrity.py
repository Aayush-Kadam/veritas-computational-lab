"""Analytic domain and synthetic export controls; no observed/human market data."""
import math
import pytest
from veritas.m2_1_heterogeneous import (
    GammaReturns, UniformReturns, audit_probability, audit_derivatives,
    bayesian_equilibria, buyer_aware_response, trust_state, posterior, welfare,
    catalogue_roots,
)
from veritas.m8_experiment import Treatment, run_synthetic_round, simulate_session, validate_records


def test_gamma_distribution_infinite_return_endpoints():
    d=GammaReturns(shape=3,scale=.45)
    assert d.cdf(math.inf)==1.
    assert d.pdf(math.inf)==0.
    assert d.cdf(-math.inf)==0. and d.pdf(-math.inf)==0.


def test_finite_gamma_shape_one_matches_exponential_primitive():
    d=GammaReturns(shape=1,scale=.45)
    for r in (0.1,.45,1.,10.):
        assert d.cdf(r)==pytest.approx(1-math.exp(-r/.45))
        assert d.pdf(r)==pytest.approx(math.exp(-r/.45)/.45)


@pytest.mark.parametrize("shape,scale",[(0,1.),(1.5,1.),(2,0.)])
def test_invalid_gamma_distribution_rejected(shape,scale):
    with pytest.raises(ValueError):
        GammaReturns(shape=shape,scale=scale)


def test_capped_audit_derivatives_and_unknown_technology():
    assert audit_derivatives(.2,1.,technology="hard")==pytest.approx((1.,0.,0.,0.))
    with pytest.raises(ValueError,match="unknown technology"):
        audit_probability(.2,.2,technology="invalid")
    with pytest.raises(ValueError,match="unknown technology"):
        audit_derivatives(.2,.2,technology="invalid")


def test_strict_high_trust_at_unit_entry_requires_full_purchase():
    # Unclipped threshold 8 > feasible entry 1, expected buyer gain at x=1 is +1.4.
    d=UniformReturns(1.,2.);pi=.8;g=2.;loss=1.
    gain=posterior(pi,1.)*g-(1-posterior(pi,1.))*loss
    assert gain>0.
    es=bayesian_equilibria(.05,.1,d,pi=pi,g=g,loss=loss,grid=401)
    assert len(es)==1 and es[0]["x"]==1.
    assert es[0]["buyer_purchase"]==1. and es[0]["kind"]=="high-trust"
    assert es[0]["residual"]<1e-8
    assert trust_state(pi,1.,g,loss)=="high"
    # Even a supplied indifference mixing probability cannot override strict gain.
    assert buyer_aware_response(1.,.05,.1,d,pi=pi,g=g,loss=loss,purchase_at_indifference=0)==1.


def test_exact_unit_indifference_may_mix_but_preserves_entry_residual():
    d=UniformReturns(1.,2.);es=bayesian_equilibria(.05,.1,d,pi=.5,g=1.,loss=1.,grid=401)
    assert len(es)==1 and es[0]["x"]==1.
    assert es[0]["kind"]=="trust-boundary"
    assert 0<=es[0]["buyer_purchase"]<=1 and es[0]["residual"]<1e-8


def test_welfare_at_unit_entry_uses_true_buyer_best_response():
    pi=.8;x=1.;A=.1;c=.05;g=2.;loss=1.;k=.1
    q=audit_probability(x,A,pi)
    expected=pi*g-(1-pi)*x*(1-q)*loss-(1-pi)*x*c-k*q
    assert welfare(x,c,A,pi,g=g,loss=loss,k=k,honest_trade=False)==pytest.approx(expected)


def test_sign_change_at_discontinuity_is_not_a_false_root():
    assert catalogue_roots(lambda x:-.25 if x<.4 else .25,grid=301)==[]


def synthetic_rows():
    return simulate_session(session_id="SYNTHETIC_UNIT",treatment=Treatment(10,8),rounds=1,market_size=8,seed=1)


def test_synthetic_payoff_mutation_is_detected():
    rows=synthetic_rows();assert validate_records(rows)==[]
    rows[0]["seller_payoff"]+=999
    assert any("seller payoff" in e.lower() for e in validate_records(rows))


def test_synthetic_survival_and_buyer_payoff_mutation_is_detected():
    rows=synthetic_rows();row=next(r for r in rows if not r["quality"] and r["verified"])
    assert row["display_attempt"] and not row["display_survived"]
    row["display_survived"]=1
    # Verified low-quality claim cannot survive in this synthetic schema.
    assert any("survival" in e.lower() for e in validate_records(rows))
    rows=synthetic_rows();rows[0]["buyer_payoff"]+=999
    assert any("buyer payoff" in e.lower() for e in validate_records(rows))


def test_export_tampered_schema_and_missing_field_rejected():
    rows=synthetic_rows()
    rows[0]["schema_version"]="unknown"
    del rows[1]["buyer_id"]
    errors=validate_records(rows)
    assert any("schema" in e.lower() for e in errors)
    assert any("missing" in e.lower() for e in errors)


def test_validator_rejects_invalid_binary_nondisplay_states():
    rows=synthetic_rows();rows[0].update(display_attempt=0,verified=1,display_survived=1,synthetic=2)
    errors=validate_records(rows)
    assert any("not binary" in e for e in errors)
    assert any("non-attempt was verified" in e for e in errors)
    assert any("non-attempt survived" in e for e in errors)


def test_synthetic_session_parameters_guarded():
    with pytest.raises(ValueError):run_synthetic_round(session_id="UNIT",round_number=1,treatment=Treatment(1,2),prevalence_high=0.)
    with pytest.raises(ValueError):simulate_session(session_id="UNIT",treatment=Treatment(1,2),rounds=0)
    with pytest.raises(ValueError):Treatment(1,9).validate(8)


def test_sweep_row_does_not_mislabel_strict_unit_entry_as_low_trust():
    import runpy
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    row=runpy.run_path(str(root/"scripts/reproduce_m2_1.py"))["root_rows"](
        UniformReturns(1.,2.),"rational",.05,.1,pi=.8)
    assert row["number_of_equilibria"]==1
    assert row["stable_equilibria"]=="1"
    assert row["trust_state"]=="high"
    assert row["stable_low_trust_equilibria"]==0
