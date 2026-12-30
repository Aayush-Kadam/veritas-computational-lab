"""Deterministic core and synthetic dry-run tools for the VERITAS experiment.

This module contains no recruitment, payment, or network functionality.  It is
safe to use before ethics approval because every actor is an explicit bot.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from random import Random
from typing import Iterable


SCHEMA_VERSION = "m8.1"


@dataclass(frozen=True)
class Treatment:
    cost: int
    capacity: int

    def validate(self, market_size: int) -> None:
        if self.cost < 0:
            raise ValueError("fabrication cost must be non-negative")
        if not 0 <= self.capacity <= market_size:
            raise ValueError("capacity must lie between zero and market size")


@dataclass(frozen=True)
class RoundRecord:
    schema_version: str
    session_id: str
    round_number: int
    market_id: str
    seller_id: str
    buyer_id: str
    quality: int
    fabrication_cost: int
    verification_capacity: int
    display_attempt: int
    verified: int
    display_survived: int
    buyer_purchase: int
    seller_payoff: int
    buyer_payoff: int
    synthetic: int


def allocate_verification(attempts: Iterable[int], capacity: int, rng: Random) -> list[int]:
    """Randomly select attempted displays for verification, up to capacity."""
    attempt_list = list(attempts)
    candidates = [i for i, attempted in enumerate(attempt_list) if attempted]
    selected = set(rng.sample(candidates, min(capacity, len(candidates))))
    return [int(i in selected) for i in range(len(attempt_list))]


def run_synthetic_round(
    *,
    session_id: str,
    round_number: int,
    treatment: Treatment,
    market_size: int = 8,
    prevalence_high: float = 0.5,
    seed: int = 1,
) -> list[RoundRecord]:
    """Run one explicitly synthetic market round with simple behavioral bots."""
    treatment.validate(market_size)
    if not 0 < prevalence_high < 1:
        raise ValueError("prevalence_high must be strictly between zero and one")
    rng = Random(seed)
    qualities = [int(rng.random() < prevalence_high) for _ in range(market_size)]
    # High types display almost always. Low types respond monotonically to cost.
    low_attempt_probability = max(0.02, min(0.98, 0.88 - treatment.cost / 125))
    attempts = [int(rng.random() < (0.96 if q else low_attempt_probability)) for q in qualities]
    verified = allocate_verification(attempts, treatment.capacity, rng)
    survived = [int(a and not (v and not q)) for a, v, q in zip(attempts, verified, qualities)]
    surviving_quality = [q for q, s in zip(qualities, survived) if s]
    posterior = sum(surviving_quality) / len(surviving_quality) if surviving_quality else prevalence_high
    # Heterogeneous rational thresholds implement Bayesian demand discipline.
    thresholds = [rng.random() for _ in range(market_size)]
    purchases = [int(s and posterior >= z) for s, z in zip(survived, thresholds)]
    records: list[RoundRecord] = []
    for i, (q, a, v, s, buy) in enumerate(zip(qualities, attempts, verified, survived, purchases)):
        seller_payoff = 100 * buy - (treatment.cost if (a and not q) else 0)
        buyer_payoff = buy * (120 if q else -120)
        records.append(
            RoundRecord(
                schema_version=SCHEMA_VERSION,
                session_id=session_id,
                round_number=round_number,
                market_id=f"{session_id}-r{round_number}",
                seller_id=f"S{i:02d}",
                buyer_id=f"B{i:02d}",
                quality=q,
                fabrication_cost=treatment.cost,
                verification_capacity=treatment.capacity,
                display_attempt=a,
                verified=v,
                display_survived=s,
                buyer_purchase=buy,
                seller_payoff=seller_payoff,
                buyer_payoff=buyer_payoff,
                synthetic=1,
            )
        )
    return records


def simulate_session(
    *, session_id: str, treatment: Treatment, rounds: int = 24, market_size: int = 8, seed: int = 1
) -> list[dict[str, int | str]]:
    if rounds < 1:
        raise ValueError("rounds must be positive")
    output: list[dict[str, int | str]] = []
    for round_number in range(1, rounds + 1):
        records = run_synthetic_round(
            session_id=session_id,
            round_number=round_number,
            treatment=treatment,
            market_size=market_size,
            seed=seed + round_number,
        )
        output.extend(asdict(record) for record in records)
    return output


def validate_records(records: list[dict[str, int | str]]) -> list[str]:
    """Return validation errors; an empty list means the export is internally valid."""
    errors: list[str] = []
    required = set(RoundRecord.__dataclass_fields__)
    for row_number, row in enumerate(records, start=1):
        missing = required - set(row)
        if missing:
            errors.append(f"row {row_number}: missing {sorted(missing)}")
            continue
        if row["schema_version"] != SCHEMA_VERSION:
            errors.append(f"row {row_number}: unknown schema version")
        binary_fields = ("quality", "display_attempt", "verified", "display_survived", "buyer_purchase", "synthetic")
        for field in binary_fields:
            if row[field] not in (0, 1):
                errors.append(f"row {row_number}: {field} is not binary")
        if row["verified"] and not row["display_attempt"]:
            errors.append(f"row {row_number}: non-attempt was verified")
        if row["display_survived"] and not row["display_attempt"]:
            errors.append(f"row {row_number}: non-attempt survived")
        if row["buyer_purchase"] and not row["display_survived"]:
            errors.append(f"row {row_number}: purchase without surviving display")
        # Synthetic m8.1 exports are generated by run_synthetic_round. Check the
        # exact transition/payoff rules, without imposing bot rules on human data.
        if row["synthetic"] == 1 and all(row[field] in (0, 1) for field in binary_fields):
            q, a, v, buy = (row[field] for field in ("quality", "display_attempt", "verified", "buyer_purchase"))
            if row["display_survived"] != int(a and not (v and not q)):
                errors.append(f"row {row_number}: inconsistent synthetic display survival")
            cost = row["fabrication_cost"]
            if not isinstance(cost, int) or cost < 0:
                errors.append(f"row {row_number}: invalid synthetic fabrication cost")
            elif row["seller_payoff"] != 100 * buy - (cost if (a and not q) else 0):
                errors.append(f"row {row_number}: inconsistent synthetic seller payoff")
            if row["buyer_payoff"] != buy * (120 if q else -120):
                errors.append(f"row {row_number}: inconsistent synthetic buyer payoff")
    return errors
