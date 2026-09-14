def minimum_fine(R, c, d):
    if c >= R: return 0.0
    if d <= 0: return float("inf")
    return (R-c)/d
