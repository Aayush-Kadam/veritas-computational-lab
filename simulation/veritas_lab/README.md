# VERITAS Lab

Verdict: **LAB-PASS**.

Run locally from the repository root:

```text
set PYTHONPATH=src;simulation\m8_5\src
streamlit run simulation\veritas_lab\app.py
```

The Lab exposes all requested primitives, static and adaptive modes, seven documented
presets, live `x/s/D/mu` paths, theoretical elasticities and feedback, response maps,
forces, equilibrium branches, paired-seed treatment experiments, and local JSON/CSV
exports. Expensive simulations are cached by complete configuration.

Every page labels results **SIMULATED MODEL OUTCOME**. The app uses no network service,
paid API, human-subject mode, or human data.
