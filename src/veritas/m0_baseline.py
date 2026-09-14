"""M0 binary signaling benchmark."""
from dataclasses import dataclass


def trade_threshold(g: float, loss: float) -> float:
    return loss / (g + loss)


def prior_trade(pi: float, g: float, loss: float) -> bool:
    return pi * g - (1 - pi) * loss >= 0


def separation_condition(R: float, c_low: float, c_high: float = 0.0) -> bool:
    """R-c_H >= 0 and low type weakly prefers not to mimic."""
    return R >= c_high and c_low >= R


def differential_cost_condition(R: float, c_low: float, c_high: float) -> bool:
    """With an outside option of no evidence/no sale, absolute—not differential—costs enter ICs."""
    return separation_condition(R, c_low, c_high)


@dataclass(frozen=True)
class BaselineRegime:
    separation: bool
    trade_if_pooling: bool
    signal_collapse: bool
    market_collapse: bool


def classify(pi: float, g: float, loss: float, R: float, c_low: float, c_high: float = 0.0) -> BaselineRegime:
    sep = separation_condition(R, c_low, c_high)
    trade = prior_trade(pi, g, loss)
    return BaselineRegime(sep, trade, not sep, (not sep) and (not trade))
