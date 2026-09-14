from dataclasses import dataclass


@dataclass(frozen=True)
class Parameters:
    pi: float = 0.4
    g: float = 2.0
    loss: float = 2.0
    R: float = 1.0
    c: float = 0.4
    c_h: float = 0.0
    k: float = 0.3
    A: float = 0.25
    lam: float = 1.0
    d: float = 0.5
    F: float = 0.0
    rho: float = 1.0
    delta: float = 0.8
    reset: float = 0.1
    N: int = 2

    def __post_init__(self):
        if not 0 < self.pi < 1: raise ValueError("pi must lie in (0,1)")
        if min(self.g, self.loss, self.R) <= 0: raise ValueError("g, loss, R must be positive")
        if min(self.c, self.c_h, self.k, self.A, self.F) < 0: raise ValueError("costs/capacity must be nonnegative")
        if not 0 <= self.d <= 1 or not 0 <= self.rho <= 1: raise ValueError("probabilities invalid")
        if not 0 <= self.delta < 1 or not 0 <= self.reset <= 1: raise ValueError("dynamic parameters invalid")
