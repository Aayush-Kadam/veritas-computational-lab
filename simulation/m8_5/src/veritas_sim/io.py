from __future__ import annotations

import csv
import json
from pathlib import Path

from .engine import MarketResult


def export_result(result: MarketResult, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "result.json").write_text(json.dumps(result.to_dict(), indent=2, allow_nan=True) + "\n", encoding="utf-8")
    if result.periods:
        with (directory / "periods.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(result.periods[0]))
            writer.writeheader()
            writer.writerows(result.periods)
