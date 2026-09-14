from pathlib import Path
import csv


ROOT = Path(__file__).resolve().parents[1]


def test_paper_frontier_recorded():
    path = ROOT / "results" / "paper" / "frontier.csv"
    if not path.exists():
        return
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 257
    interior = [r for r in rows if r["plausibility_flag"] == "none" and float(r["x_L"]) > 1e-6]
    assert len(interior) == 2


def test_paper_figure_contract():
    fig = ROOT / "figures" / "paper"
    if not fig.exists():
        return
    expected = {f"figure{i}_{name}.{ext}" for i, name in
                [(1, "forces"), (2, "equilibria"), (3, "frontier"), (4,"cost_shock")]
                for ext in ("pdf", "png")}
    assert expected <= {p.name for p in fig.iterdir()}
