def trust_price_index(pi, gamma, verification_unit_cost, accuracy=1.0):
    """Minimum linear verification expenditure to lift confidence to gamma.

    Verification converts an audited observation into certainty with probability
    `accuracy`; convex or capacity costs are outside this benchmark.
    """
    if not 0 < gamma < 1: raise ValueError("gamma must lie in (0,1)")
    if gamma <= pi: return 0.0
    if accuracy <= pi: return float("inf")
    intensity = min(1.0,(gamma-pi)/(accuracy-pi))
    return intensity*verification_unit_cost
