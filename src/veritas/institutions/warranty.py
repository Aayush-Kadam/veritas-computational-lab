def separating_warranty(R, c, failure_low=1.0, failure_high=0.0):
    gap = failure_low-failure_high
    return float("inf") if gap <= 0 else max(0.0,(R-c)/gap)
