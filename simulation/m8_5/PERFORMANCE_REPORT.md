# M8.5 performance report

Benchmarked on Windows 11, CPython 3.12.10. Single-period runs include analytical root
enumeration and vectorized finite-agent decisions.

| Agents per side | Total agents | Seconds | Decisions/second |
|---:|---:|---:|---:|
| 100 | 200 | 0.0751 | 2,665 |
| 1,000 | 2,000 | 0.0236 | 84,674 |
| 10,000 | 20,000 | 0.0248 | 804,881 |
| 100,000 | 200,000 | 0.0435 | 4,601,096 |

Small-run timings are dominated by fixed equilibrium enumeration and timer noise.
The maximum validated population is 100,000 agents per side (200,000 total). This is
adequate for finite-population analysis; further optimization would be premature.
