import json
import platform
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "simulation" / "m8_5" / "src")]
from veritas_sim import MarketConfig, run_market

rows = []
for n in (100, 1_000, 10_000, 100_000):
    start = perf_counter()
    run_market(MarketConfig(seed=8500+n, n_sellers=n, n_buyers=n))
    elapsed = perf_counter()-start
    rows.append({"agents_per_side": n, "total_agents": 2*n, "seconds": elapsed,
                 "agent_decisions_per_second": 2*n/elapsed})
payload = {"python": sys.version, "platform": platform.platform(), "benchmarks": rows}
path = ROOT / "simulation" / "m8_5" / "performance.json"
path.write_text(json.dumps(payload, indent=2)+"\n", encoding="utf-8")
print(json.dumps(payload, indent=2))
