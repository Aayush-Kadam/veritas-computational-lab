# Final computational audit

Verdict: **PUBLIC-COMPUTATIONAL-RELEASE-READY**, subject to contributor and repository
metadata completion. No external publication was performed.

1. **Analytical reproduction:** Yes. Nineteen M8.5 regressions cover the named oracle
   results. One genuine evidence-state mismatch was found and repaired.
2. **Cheap evidence in finite populations:** Yes on stable, identified branches; lower
   cost raises `x`. Small risk sets add material noise.
3. **Congestion amplification:** Yes where `E_C>E_B`; 520 factorial cells are in that
   region. This is conditional, not universal.
4. **Bayesian attenuation:** Yes in rational threshold models; strong discipline can
   make the response slope negative and ensure uniqueness.
5. **Structural ratios:** Sometimes. Mean `E_B` and `E_C` are useful with a strong first
   stage, but weak denominators cause complete or 64.2% failure in three designs.
   `E_F` and `Delta` are more fragile.
6. **Theory failures:** None inside stated assumptions. Outside them, finite changes,
   root switching, weak first stages, small risk sets, and heavy choice noise break
   simple recovery or interpretation.
7. **Multiplicity:** The analytical three-root benchmark is reproduced. Economic
   realization is branch- and dynamics-dependent, so robustness is limited.
8. **Noisy behavior:** Moderate noise preserves the qualitative mechanism; heavy noise
   materially changes levels and weakens rational comparative-static meaning.
9. **Reproducibility:** Yes. Seeds, full configs, versions, tests, generated tables,
   figures, and a one-command pipeline are included.
10. **Release honesty:** Yes. Every interface and README labels outputs model-generated,
    the mixed recovery verdict is prominent, and no human data are claimed.

The public archive allowlist excludes the human experiment, ethics/launch material,
caches, private notes, and unrelated artifacts. The human-subject gate in the working
repository remains locked.
