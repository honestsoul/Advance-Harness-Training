"""Build checkpoints L2 to L7 and app/ from the starter and reference packages.

Maintainer script. Checkpoint LN = the agent at the end of level N.
L1_plain is the starter (level 1 is the plain Gemini call, which needs no
change to the agent). L2_rag swaps in the vector only retrieval from
maintainer/stages/. Every later level swaps in one finished file from
reference/. L7_evals equals the reference.
Run it after editing checkpoints/L1_plain, maintainer/stages or reference/.
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "checkpoints" / "L1_plain" / "trailhead_agent"
REFERENCE = ROOT / "reference" / "trailhead_agent"
STAGES_DIR = ROOT / "maintainer" / "stages"
STAGES = [
    ("L2_rag", "retrieval.py", STAGES_DIR / "retrieval_rag.py"),
    ("L3_hybrid", "retrieval.py", REFERENCE / "retrieval.py"),
    ("L4_guardrails", "guardrails.py", REFERENCE / "guardrails.py"),
    ("L5_tools", "tools.py", REFERENCE / "tools.py"),
    ("L6_memory", "memory.py", REFERENCE / "memory.py"),
    ("L7_evals", "observability.py", REFERENCE / "observability.py"),
]


def main(rebuild_app: bool = False) -> None:
    finished: dict[str, Path] = {}
    for folder, module, source in STAGES:
        finished[module] = source
        dest = ROOT / "checkpoints" / folder / "trailhead_agent"
        if dest.parent.exists():
            shutil.rmtree(dest.parent)
        shutil.copytree(STARTER, dest, ignore=shutil.ignore_patterns("__pycache__"))
        for m, src in finished.items():
            shutil.copy(src, dest / m)
        print(f"built checkpoints/{folder}")
    app = ROOT / "app" / "trailhead_agent"
    if rebuild_app and app.exists():
        shutil.rmtree(app)
    if not app.exists():
        shutil.copytree(STARTER, app, ignore=shutil.ignore_patterns("__pycache__"))
        print("built app/ from the starter")


if __name__ == "__main__":
    import sys

    main(rebuild_app="--rebuild-app" in sys.argv)
