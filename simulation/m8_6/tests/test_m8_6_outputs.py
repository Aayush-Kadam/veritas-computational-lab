import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "simulation" / "m8_6"


def test_run_scale_and_synthetic_label():
    summary = json.loads((OUT / "run_summary.json").read_text())
    assert summary["markets"] >= 20_000
    assert summary["synthetic_agent_decisions"] >= 20_000_000
    assert summary["human_data"] is False


def test_required_results_and_phase_figures_exist():
    assert (OUT / "MONTE_CARLO_RESULTS.csv").stat().st_size > 100_000
    assert (OUT / "STRUCTURAL_RECOVERY.csv").stat().st_size > 1_000
    for name in ("phase_x_mean.png", "phase_D_mean.png", "finite_population.png", "noise_robustness.png"):
        assert (OUT / "figures" / name).stat().st_size > 1_000


def test_structural_recovery_reports_failures_and_coverage():
    rows = list(csv.DictReader((OUT / "STRUCTURAL_RECOVERY.csv").open()))
    assert {row["parameter"] for row in rows} == {"E_B", "E_C", "E_F", "Delta"}
    assert any(float(row["failure_rate"]) == 1 for row in rows)
    assert all("truth_in_mean_ci95" in row for row in rows)
