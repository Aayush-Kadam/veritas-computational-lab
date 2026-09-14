# Structured parameter space

The 1,728-cell factorial crosses:

- `c`: 0.25, 0.41, 0.55;
- `A`: 0.4, 0.8, 1.2;
- congestion strength: 0.7, 1.3;
- prior high quality: 0.3, 0.5;
- seller returns: Uniform(0,2), Lognormal(0,0.4), Gamma(3,0.45);
- buyer thresholds: Uniform and Beta(2,5);
- seller response: rational or logit (inverse noise 20);
- buyer response: rational or logit (inverse noise 20);
- population per side: 100 or 1,000;
- 12 independent seeds per cell.

These values bracket demand-dominated, congestion-dominated, interior, near-boundary,
and noisy-response environments already motivated by the VERITAS primitives. They are
not a claim about empirical calibration. The main factorial uses smooth rational
congestion; M8.5 separately validates hard-cap and exponential technologies.
