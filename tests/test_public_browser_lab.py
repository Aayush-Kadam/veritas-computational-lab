from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_browser_lab_is_self_contained_and_clearly_labeled():
    index = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    script = (ROOT / "docs" / "app.js").read_text(encoding="utf-8")
    assert "SIMULATED MODEL OUTCOME" in index
    assert all(name in index for name in ("Fabrication cost", "Verification capacity", "Buyer discipline", "Population", "Seed"))
    assert all(key in script for key in ("EF", "EC", "EB", "Delta", "environment_x"))
    assert "fetch(" not in script


def test_browser_lab_uses_seeded_runs_and_no_remote_dependencies():
    index = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "mulberry32" in (ROOT / "docs" / "app.js").read_text(encoding="utf-8")
    assert "https://" not in index.replace("https://github.com/Aayush-Kadam/veritas-computational-lab", "")
