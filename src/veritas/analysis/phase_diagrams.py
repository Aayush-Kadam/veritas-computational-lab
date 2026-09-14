from veritas.m2_congestion import equilibria


def regime_grid(costs, capacities, **base):
    return [[len(equilibria(c=c,A=A,**base)) for A in capacities] for c in costs]
