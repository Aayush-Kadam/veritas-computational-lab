import random
from veritas.parameters import Parameters
from veritas.m7_welfare import evaluate_congestion


def monte_carlo(n=100, seed=1729):
    rng=random.Random(seed)
    out=[]
    for _ in range(n):
        p=Parameters(pi=rng.uniform(.1,.9),c=rng.uniform(0,1),A=rng.uniform(.05,1))
        out.append(evaluate_congestion(p,rng.random()))
    return out
