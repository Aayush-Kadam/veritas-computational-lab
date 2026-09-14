from pathlib import Path

from streamlit.testing.v1 import AppTest


APP = Path(__file__).resolve().parents[1] / "app.py"


def test_app_loads_and_labels_synthetic_output():
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not at.exception
    assert any("SIMULATED MODEL OUTCOME" in item.value for item in at.caption)
    assert len(at.metric) >= 10
    assert len(at.download_button) == 3


def test_paired_treatment_runs():
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    at.button(key="paired").click().run(timeout=20)
    assert not at.exception
    assert at.warning


def test_seed_reproducibility_through_ui():
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    first = at.caption[-1].value
    at.number_input[0].set_value(8501).run(timeout=20)
    assert at.caption[-1].value == first
