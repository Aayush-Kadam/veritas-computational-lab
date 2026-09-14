# Finite-population analysis

One hundred seeds at each N are compared with a fixed 100,000-agent reference.

| N per side | abs bias x | abs bias s | abs bias D | abs bias mu |
|---:|---:|---:|---:|---:|
| 50 | 0.0139 | 0.0580 | 0.0412 | 0.0239 |
| 100 | 0.0067 | 0.0164 | 0.0135 | 0.0167 |
| 500 | 0.0005 | 0.0022 | 0.0021 | 0.0008 |
| 1,000 | 0.0025 | 0.0090 | 0.0011 | 0.0029 |
| 10,000 | 0.0003 | 0.0012 | 0.0002 | 0.0021 |

The non-monotone sample biases at N=1,000 are Monte Carlo variation, not a claimed
convergence violation. Standard deviations fall strongly with N. Survival `s` is the
noisiest measure in small markets because its denominator is the endogenous number of
deceptive attempts. N=50 is materially unreliable for response-ratio work; N>=500 is
adequate for the baseline level comparisons, though local finite-difference recovery
requires more precision.
