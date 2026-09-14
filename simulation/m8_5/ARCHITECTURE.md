# Architecture

`MarketConfig` is the immutable contract. `agents.py` samples heterogeneous primitives
and implements four decision classes. `verification.py` applies only theory-approved
audit technologies. `engine.py` selects an analytic environment in static mode or
updates an explicitly adaptive environment, simulates finite populations, and reports
period and aggregate metrics. `io.py` exports JSON and CSV.

The core paper modules supply posterior beliefs, demand, audit probability, equilibria,
elasticities, amplification, and welfare. Static simulation selects the analytical root
nearest `initial_x`; therefore root selection is explicit. Adaptive paths are labeled
adaptive and are never called PBE.
