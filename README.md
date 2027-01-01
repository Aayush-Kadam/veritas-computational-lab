# VERITAS

## Verification congestion and the market discipline of deception

VERITAS studies a market in which low-quality sellers can fabricate persuasive
evidence, verification capacity is scarce, and heterogeneous Bayesian buyers withdraw
demand when the surviving evidence pool becomes less credible.

**Browser lab:** <https://aayush-kadam.github.io/veritas-computational-lab/>

> **All computational results in this repository are model-generated. They are not
> human-subject observations, field data, causal empirical estimates, or validation of
> human behavior.**

The core seller-entry map is

`T(x) = 1 - F(c / H(x))`, where `H(x) = s(x)D(x)`.

At an interior equilibrium its slope decomposes as

`T_x = E_F (E_C - E_B)`,

where `E_F` is seller participation sensitivity, `E_C` is the verification-congestion
elasticity of deceptive survival, and `E_B` is Bayesian demand discipline. A pure cost
shock can identify the response ratios `E_B=-e_D/e_x` and `E_C=e_s/e_x` when exclusion,
same-branch, and non-weak-denominator conditions hold.

## What is included

- `paper_tradeoff/`: submission manuscript and appendices.
- `src/veritas/`: analytical theory and theorem-oracle implementation.
- `simulation/m8_5/`: vectorized agent-based simulator with rational, logit-noisy,
  bounded-Bayesian, and random benchmark agents.
- `simulation/m8_6/`: 23,276-market computational experiment, structural recovery,
  finite-population analysis, noise robustness, counterexamples, figures, and tables.
- `simulation/veritas_lab/`: free local Streamlit research interface.
- `docs/`: dependency-free public browser simulator for GitHub Pages.
- `tests/` and milestone test directories: analytical, simulation, output, and UI tests.

The human experiment remains a future extension and is fail-closed. No human data are
included in the computational release.

## Use the browser lab

The public website reproduces the core market mechanism entirely in the browser. It
exposes fabrication cost, verification capacity and congestion, prior quality, buyer
discipline, seller and buyer decision noise, population size, and seed. It reports
`x`, `s`, `D`, `μ`, `E_F`, `E_C`, `E_B`, and `Δ`, with a downloadable JSON record of
each simulated run. The Streamlit lab remains the more advanced local interface.

## Quick start

```text
python -m pip install -e .[dev,lab]
python -m pytest -q
python scripts/reproduce_computational.py
```

Run the local Lab:

```text
streamlit run simulation/veritas_lab/app.py
```

On Windows Command Prompt, if the package is not installed editable, first set:

```text
set PYTHONPATH=src;simulation\m8_5\src
```

## Reproduce the computational results

`python scripts/reproduce_computational.py` reruns M8.6, the theorem-regression suite,
the output checks, and the Streamlit headless tests. The same seed and configuration
reproduce all economic outcomes; only wall-clock metadata changes.

M8.6 uses a structured 1,728-cell design with 12 seeds per cell plus dedicated recovery,
finite-population, and noise experiments. The archived run contains 23,276 markets and
29,219,600 synthetic decisions. The overall verdict is **COMPUTATIONAL-EVIDENCE-MIXED**:
the mechanism and finite-population convergence are strong, while structural recovery
is fragile under weak cost first stages and near-singular response denominators.

## Tests

```text
python -m pytest -q
python -m pytest -q simulation/m8_5/tests simulation/m8_6/tests simulation/veritas_lab/tests
```

The analytical theory is the simulator's oracle. Tests cover the posterior and demand
mapping, participation threshold, amplification identity, strong-discipline uniqueness,
comparative-static signs, demand-loss restriction, multiplicity benchmark, deterministic
replay, supported agents and technologies, generated outputs, and Lab interactions.

## Public release and citation

Build a disclosure-minimized public archive with:

```text
python scripts/build_public_release.py --output VERITAS-v0.1-computational-lab.zip
```

The builder uses a strict allowlist and excludes human-subject materials, caches,
private notes, credentials, and internal working artifacts. Citation metadata are in
`CITATION.cff` and `.zenodo.json`. The MIT license covers the code and documentation;
third-party software remains under its own license.

Repository: <https://github.com/Aayush-Kadam/veritas-computational-lab>

Release: <https://github.com/Aayush-Kadam/veritas-computational-lab/releases/tag/v0.1-computational-lab>

## Limitations

The parameter values are theoretical designs rather than empirical calibration.
Adaptive paths are not labeled PBE. Static outcomes require explicit root selection.
Finite-population survival is noisy when deceptive attempts are rare. Response-ratio
recovery can be unidentified or unstable with weak denominators. Logit and bounded-
Bayesian agents are robustness devices, not estimates of psychology. External economist
review and any future ethics-approved human experiment remain separate workstreams.

### Restricted endogenous capacity benchmark (private additive candidate)

The `veritas.m2_4_endogenous_capacity.EndogenousCapacityBenchmark` API provides a
reusable analytical diagnostic distinct from the existing behavioral `adaptive`
mode in the computational Lab. It uses rational auditing with λ=1, uniform seller
returns on [0,2], a power distribution of Bayesian buyer thresholds, and a
contemporaneous verification rule `A(x)=A0+kappa*M(x)`. At a supplied verified
interior equilibrium, `compare_interior(x)` compares the slope of the adaptive
entry map to that of a fixed-capacity map anchored to the same capacity at that
state. `response(x)` evaluates the actual adaptive response. For example:

```python
from veritas.m2_4_endogenous_capacity import EndogenousCapacityBenchmark
model = EndogenousCapacityBenchmark(pi=.2, A0=.05, kappa=1, alpha=.75, cost=.5)
print(model.compare_interior(.18635566323922043))
```

The signed slope reduction is nonnegative, but the local discrete stability
margin need not improve: a negative slope can cross −1. The diagnostic excludes
boundary and clipped states, rejects off-equilibrium inputs and reports marginal
cases as inconclusive. This is a conditional synthetic model comparison, not
root enumeration, global dynamics, budget-balanced capacity provision, welfare,
empirical evidence or policy recommendation. The existing browser/Streamlit
controls, historical simulations, manuscript and frozen release outputs are unchanged.

Numerical boundary guard: compare_interior refuses states, buyer posteriors,
sale probabilities or seller thresholds unresolved near numerical boundaries,
using max(tolerance, 64 ulps at 1). This is conservative and may reject
mathematically valid interior cases; it is not rigorous root certification.
