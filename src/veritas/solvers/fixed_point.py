import numpy as np


def _bisect(fun, a, b, tol=1e-12, iterations=100):
    fa = fun(a)
    for _ in range(iterations):
        m = (a+b)/2
        fm = fun(m)
        if abs(fm) < tol or b-a < tol: return m
        if fa*fm <= 0: b = m
        else: a, fa = m, fm
    return (a+b)/2


def fixed_points(mapping, grid_size=4001, tol=1e-9):
    grid = np.linspace(0.0, 1.0, grid_size)
    vals = np.array([mapping(z) - z for z in grid])
    roots = []
    for a, b, fa, fb in zip(grid[:-1], grid[1:], vals[:-1], vals[1:]):
        if abs(fa) < tol: roots.append(float(a))
        if fa * fb < 0: roots.append(float(_bisect(lambda z: mapping(z) - z, a, b)))
    if abs(vals[-1]) < tol: roots.append(1.0)
    return sorted({round(r, 10) for r in roots})
