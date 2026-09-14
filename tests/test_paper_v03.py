import pytest

from veritas.paper_v03 import (
    recover_from_cost_elasticities, recover_from_pure_shifter,
    sharpness_primitives,
)


def test_full_structural_recovery():
    EF, EC, EB = 1.2, 0.5, 0.2
    delta = 1 - EF * (EC - EB)
    ex = -EF / delta
    recovered = recover_from_cost_elasticities(ex, EB * EF / delta, -EC * EF / delta)
    assert recovered["E_F"] == pytest.approx(EF)
    assert recovered["E_C"] == pytest.approx(EC)
    assert recovered["E_B"] == pytest.approx(EB)
    assert recovered["Delta"] == pytest.approx(delta)


def test_unknown_first_stage_cancels():
    first_stage = -0.37
    ex, eD, es = -1.4, 0.28, -0.7
    z = recover_from_pure_shifter(ex * first_stage, eD * first_stage, es * first_stage)
    assert z == pytest.approx({"E_B": -eD / ex, "E_C": es / ex})


@pytest.mark.parametrize("eta", [1e-1, 1e-3, 1e-6])
def test_explicit_sharpness_family(eta):
    z = sharpness_primitives(eta)
    assert 0 < z["slack"] < eta
    assert z["x_L"] < z["x_H"]
    assert 0 < z["s_L"] < z["s_H"] < 1
    assert z["r_H"] < z["r_L"]


def test_identification_rank_restrictions():
    with pytest.raises(ValueError):
        recover_from_cost_elasticities(0, 1, -1)
    with pytest.raises(ValueError):
        recover_from_pure_shifter(0, 1, -1)
