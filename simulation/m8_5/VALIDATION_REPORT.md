# M8.5 validation report

Verdict: **SIMULATOR-PASS**.

Seventeen simulator tests pass. They cover deterministic replay, all four behavior
classes, all three verification technologies, the posterior formula at 100,000 agents,
the exact master amplification identity, the known three-equilibrium benchmark, the
equilibrium-pair demand-loss restriction, uniqueness under strong Bayesian discipline,
and correct labeling of adaptive dynamics. The 88 pre-existing repository tests also
pass.

The oracle initially detected that verified genuine displays had been pooled with
unverified evidence, overstating buyer credibility. The engine was corrected to compute
`mu` only from unaudited surviving displays. This failed test is retained in the history
as a useful computational falsification.

Limitations: finite populations approximate continuum shares; discrete thresholds use
a uniform grid benchmark; bounded-Bayesian noise is a robustness device, not a model of
human cognition; static root selection depends explicitly on `initial_x`; and adaptive
convergence is not PBE verification.
