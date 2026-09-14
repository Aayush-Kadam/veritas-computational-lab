# M8.6 massive computational experiment

Verdict: **COMPUTATIONAL-EVIDENCE-MIXED**.

The structured design ran 23,276 synthetic markets (29,219,600 agent decisions) in
19.82 seconds on Windows 11. The main factorial contains 1,728 cells and 12 independent
seeds per cell. It varies fabrication cost, verification capacity, congestion strength,
prior quality, three seller-return families, two buyer-threshold families, rational or
logit response, and population size. Dedicated modules add structural recovery, finite-
population convergence, and noise robustness.

Across the factorial, 520 cells are congestion-dominated (`E_C > E_B`). Lower cost
raises deceptive entry in the theory-consistent stable comparisons, and stronger
congestion expands the region in which the net feedback is positive. Strong buyer
discipline attenuates the response. The known multiplicity benchmark is reproduced by
the oracle, but the main factorial's explicit low-root selection does not turn every
multi-root parameterization into a high-deception outcome.

The strongest positive result is finite-population convergence: at N=500, absolute
bias relative to a 100,000-agent reference is approximately 0.0005 for `x`, 0.0022 for
`s`, 0.0021 for `D`, and 0.0008 for `mu` in the baseline scenario. The strongest
negative result is that response-ratio identification is weak-first-stage sensitive.
Two of six recovery designs fail in every replication, and a third fails in 64.2%.
Where identified, `E_B` and `E_C` means can be close to truth but individual-replication
RMSE remains large; `E_F` and `Delta` are substantially less stable.

All outputs are model-generated. They are not human or empirical evidence.
