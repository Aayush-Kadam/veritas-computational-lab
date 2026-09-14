# Agent behavior classes

- **Rational:** seller attempts iff `R_i(1-q)D-c >= 0`; buyer purchases iff `mu >= z_j`.
- **Logit-noisy:** the same payoff difference enters a logistic response with configurable
  inverse-noise parameter. Infinite inverse noise approaches rational choice.
- **Bounded-Bayesian:** seller uses the theoretical payoff rule; buyer applies the correct
  Bayesian signal direction with finite beta precision around `mu`.
- **Random:** independent 0.5 decisions used only as a falsification/sanity benchmark.

No preference, belief, or psychological bias is introduced to create a desired result.
Quality, returns, thresholds, decisions, audits, and outcomes are tracked internally;
exports default to market-period aggregates to keep large runs tractable.
