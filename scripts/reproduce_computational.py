"""One-command reproduction for the public VERITAS computational release."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
env = os.environ.copy()
env["PYTHONPATH"] = os.pathsep.join([str(ROOT / "src"), str(ROOT / "simulation" / "m8_5" / "src")])


def run(*args: str) -> None:
    subprocess.run([sys.executable, *args], cwd=ROOT, env=env, check=True)


def main() -> None:
    run("simulation/m8_6/reproduce_m8_6.py")
    run("-m", "pytest", "-q", "tests", "simulation/m8_5/tests", "simulation/m8_6/tests", "simulation/veritas_lab/tests")
    print("VERITAS computational reproduction: PASS")


if __name__ == "__main__":
    main()
