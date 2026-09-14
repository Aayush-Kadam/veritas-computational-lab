"""VERITAS agent-based computational laboratory."""

from .config import MarketConfig
from .engine import MarketResult, run_market

__all__ = ["MarketConfig", "MarketResult", "run_market"]
__version__ = "0.1.0"
