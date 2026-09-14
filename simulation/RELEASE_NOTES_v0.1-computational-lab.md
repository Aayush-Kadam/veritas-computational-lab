# VERITAS v0.1-computational-lab

This release adds:

- a vectorized agent-based market simulator with four behavior classes;
- three theory-consistent verification technologies and heterogeneous primitives;
- a 23,276-market Monte Carlo experiment with 29,219,600 synthetic decisions;
- structural response-ratio recovery and weak-denominator diagnostics;
- finite-population, behavioral-noise, multiplicity, and counterexample analyses;
- the free local Streamlit VERITAS Lab with seven scenario presets and local exports;
- a self-contained GitHub Pages simulator with seeded in-browser runs, model-path
  visualization, all headline outcomes, and downloadable JSON;
- theorem-regression, generated-output, deterministic-replay, and UI tests;
- one-command computational reproduction and an allowlisted public archive builder.

The computational verdict is **MIXED**, not promotional: levels converge well with
moderate populations, but local structural recovery can be weak or unstable. All data
are synthetic model output. No human-subject data are included.

## Reproducibility and scope

The repository includes the analytical oracle, simulation source, fixed configurations,
generated tables and figures, and automated tests. The public archive is produced from a
strict allowlist. Human-subject materials, private sources, caches, credentials, internal
working artifacts, and `toolpatch-site/` are not included.

## Scientific reading

The strongest result is close finite-population convergence in equilibrium levels by
N=500–10,000. The strongest negative result is fragile response-ratio recovery under
weak cost first stages: two of six designs fail completely and another fails 64.2% of
the time. This is a mixed computational result, not an empirical claim.
