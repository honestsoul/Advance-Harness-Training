"""Build checkpoints 01 to 05 and app/ from the starter and reference packages.

Maintainer script. Checkpoint N = the starter package with the finished
versions of modules 1..N swapped in. 05 equals the reference.
Run it after editing checkpoints/00_starter or reference/.
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "checkpoints" / "00_starter" / "trailhead_agent"
REFERENCE = ROOT / "reference" / "trailhead_agent"
STAGES = [
    ("01_retrieval", "retrieval.py"),
    ("02_tools", "tools.py"),
    ("03_memory", "memory.py"),
    ("04_guardrails", "guardrails.py"),
    ("05_eval", "observability.py"),
]


def main() -> None:
    finished: list[str] = []
    for folder, module in STAGES:
        finished.append(module)
        dest = ROOT / "checkpoints" / folder / "trailhead_agent"
        if dest.parent.exists():
            shutil.rmtree(dest.parent)
        shutil.copytree(STARTER, dest, ignore=shutil.ignore_patterns("__pycache__"))
        for m in finished:
            shutil.copy(REFERENCE / m, dest / m)
        print(f"built checkpoints/{folder} with finished {', '.join(finished)}")
    app = ROOT / "app" / "trailhead_agent"
    if not app.exists():
        shutil.copytree(STARTER, app, ignore=shutil.ignore_patterns("__pycache__"))
        print("built app/ from the starter")


if __name__ == "__main__":
    main()
