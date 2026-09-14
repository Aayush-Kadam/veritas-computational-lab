"""Build an allowlisted, disclosure-minimized public VERITAS ZIP."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_ROOTS = ("docs/", "paper_tradeoff/", "paper_build_v04/", "src/", "simulation/", "scripts/", "tests/", "figures/paper/")
ALLOWED_FILES = {"README.md", "CITATION.cff", "LICENSE", "pyproject.toml", "requirements.txt", ".zenodo.json"}
EXCLUDED_PARTS = {"__pycache__", ".pytest_cache", "screenshots", "toolpatch-site", "ethics", "launch", "dry_run"}
SECRET_PATTERNS = (
    re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"),
    re.compile(r"AWS_SECRET_ACCESS_KEY\s*=\s*\S+"),
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
)


def included(path: str) -> bool:
    normalized = path.replace("\\", "/")
    parts = set(Path(normalized).parts)
    return not (parts & EXCLUDED_PARTS) and (normalized in ALLOWED_FILES or normalized.startswith(ALLOWED_ROOTS))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
    files = [path for path in tracked if included(path)]
    for relative in files:
        data = (ROOT / relative).read_bytes()
        if relative != "scripts/build_public_release.py" and (ROOT / relative).suffix.lower() in {".md", ".py", ".toml", ".json", ".cff", ".txt", ".csv"}:
            text = data.decode("utf-8", errors="ignore")
            if any(pattern.search(text) for pattern in SECRET_PATTERNS):
                raise RuntimeError(f"possible secret marker in {relative}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for relative in files:
            archive.write(ROOT / relative, f"VERITAS/{relative}")
    print(f"wrote {len(files)} files to {args.output}")


if __name__ == "__main__":
    main()
