# M8.5 agent-based computational market simulator

VERITAS Sim is a zero-cost, vectorized computational laboratory for verification
congestion and Bayesian market discipline. It builds directly on the paper's analytic
functions; those functions remain the oracle.

The simulator supports rational, logit-noisy, bounded-Bayesian, and random agents;
Uniform, Lognormal, and Gamma seller returns; Uniform, integer-Beta, and discrete buyer
thresholds; hard-cap, smooth rational, and exponential verification; and static or
adaptive market modes.

From the repository root:

```text
set PYTHONPATH=src;simulation\m8_5\src
python simulation\m8_5\examples\run_example.py
python -m pytest -q simulation\m8_5\tests
```

Every run records its seed, complete configuration, model version, UTC creation time,
agent counts, and a deterministic configuration fingerprint. Repeated seed/configuration
pairs reproduce all economic outcomes; only the wall-clock metadata changes.

Verdict is recorded in `VALIDATION_REPORT.md`. All results are model-generated—not
human, field, or empirical data.
