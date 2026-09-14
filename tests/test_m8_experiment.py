from random import Random

import pytest

from veritas.m8_experiment import Treatment, allocate_verification, simulate_session, validate_records


def test_allocation_respects_attempts_and_capacity():
    attempts = [1, 0, 1, 1, 0]
    selected = allocate_verification(attempts, 2, Random(9))
    assert sum(selected) == 2
    assert all(not flag or attempts[i] for i, flag in enumerate(selected))


def test_synthetic_session_is_deterministic_and_valid():
    treatment = Treatment(cost=40, capacity=2)
    first = simulate_session(session_id="DRY", treatment=treatment, rounds=3, market_size=8, seed=2026)
    second = simulate_session(session_id="DRY", treatment=treatment, rounds=3, market_size=8, seed=2026)
    assert first == second
    assert len(first) == 24
    assert validate_records(first) == []
    assert all(row["synthetic"] == 1 for row in first)


def test_invalid_treatment_is_rejected():
    with pytest.raises(ValueError):
        simulate_session(session_id="DRY", treatment=Treatment(cost=-1, capacity=2))


def test_validator_detects_impossible_purchase():
    rows = simulate_session(session_id="DRY", treatment=Treatment(cost=40, capacity=2), rounds=1)
    rows[0]["display_attempt"] = 0
    rows[0]["display_survived"] = 0
    rows[0]["buyer_purchase"] = 1
    assert any("purchase without surviving display" in error for error in validate_records(rows))
