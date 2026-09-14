# Computational falsification and negative findings

1. **Evidence-state bug found and repaired.** Pooling verified genuine evidence into
   the unverified posterior overstated credibility. The theorem regression rejected it.
2. **Weak denominator destroys recovery.** At `(A,lambda)=(0.8,0.7)` and `(1.2,0.7)`,
   the local cost change produces an insufficient `x` first stage in all 120 paired
   replications. At `(1.2,1.3)`, 64.2% fail.
3. **Higher-order recovery is fragile.** Even when mean `E_B` and `E_C` are tolerable,
   `E_F` and `Delta` combine noisy elasticities through an additional near-singular
   denominator. RMSE can exceed 8 and 14 in tested designs.
4. **Conditional survival is noisy in small populations.** At N=50 its standard
   deviation is 0.228 and absolute bias is 0.058 relative to N=100,000.
5. **Multiplicity is selection-dependent.** The analytical benchmark has three roots,
   but a static computational outcome must specify a branch. Adaptive non-convergence
   or alternative attraction is not automatically PBE multiplicity.
6. **Heavy logit noise changes levels materially.** At inverse noise 2, behavior is
   close enough to random that the rational comparative-static interpretation weakens.

No theorem is rejected inside its assumptions. The failures show where measurement,
finite changes, finite populations, root selection, or behavior leave those assumptions.
