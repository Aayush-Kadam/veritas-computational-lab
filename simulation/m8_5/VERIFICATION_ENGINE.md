# Verification engine

- **Hard cap:** exactly up to `A*N` displayed claims are randomly checked.
- **Smooth rational:** each displayed claim is checked with `A/(A+lambda M)`.
- **Exponential:** each displayed claim is checked with `exp(-lambda M/A)`.

Here `M=pi+(1-pi)x`. Outputs include claim volume, theoretical audit probability,
realized audits, caught and surviving deception, and capacity utilization. Hard-cap
sampling is without replacement; smooth technologies use independent finite-population
Bernoulli checks consistent with the continuum probability.
