import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "simulation" / "m8_5" / "src")]

from veritas_sim import MarketConfig, run_market

result = run_market(MarketConfig(mode="adaptive", periods=20, seed=8501))
print(json.dumps(result.summary, indent=2))
