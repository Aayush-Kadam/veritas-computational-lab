def derivative(f, x, h=1e-5):
    lo, hi = max(0.0, x-h), min(1.0, x+h)
    return (f(hi)-f(lo))/(hi-lo)


def locally_stable(f, x):
    return abs(derivative(f, x)) < 1
