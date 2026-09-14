from __future__ import annotations

import numpy as np

from veritas.m2_1_heterogeneous import audit_probability


def verify_claims(
    rng: np.random.Generator,
    qualities: np.ndarray,
    attempts: np.ndarray,
    *,
    capacity: float,
    pi: float,
    x_environment: float,
    strength: float,
    technology: str,
) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    displayed = qualities | attempts
    indices = np.flatnonzero(displayed)
    audited = np.zeros(len(qualities), dtype=bool)
    if technology == "hard":
        cap = min(len(indices), int(round(capacity * len(qualities))))
        if cap:
            audited[rng.choice(indices, cap, replace=False)] = True
        q = cap / len(indices) if len(indices) else 0.0
    else:
        q = audit_probability(x_environment, capacity, pi, strength, technology)
        audited[indices] = rng.random(len(indices)) < q
    caught = audited & (~qualities) & attempts
    surviving_deception = attempts & (~caught)
    metrics = {
        "claim_volume": float(displayed.sum()),
        "audit_probability": float(q),
        "audited_claims": float(audited.sum()),
        "caught_deception": float(caught.sum()),
        "surviving_deception": float(surviving_deception.sum()),
        "capacity_utilization": float(audited.sum() / max(1, capacity * len(qualities))),
    }
    return surviving_deception, audited, metrics
