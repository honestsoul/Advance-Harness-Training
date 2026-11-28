"""Jump to a checkpoint if you fall behind.

    uv run python scripts/checkpoint.py list
    uv run python scripts/checkpoint.py use L3      (or just: use 3)

Your current app/ is saved to .runtime/backups/ first, so nothing is lost.
"""

from __future__ import annotations

import shutil
import sys
from datetime import datetime

from trailhead_core import paths

CHECKPOINTS = paths.REPO_ROOT / "checkpoints"
APP = paths.REPO_ROOT / "app" / "trailhead_agent"


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] == "list":
        for d in sorted(CHECKPOINTS.iterdir()):
            print(d.name)
        return
    if sys.argv[1] != "use" or len(sys.argv) != 3:
        sys.exit(__doc__)
    want = sys.argv[2].upper()
    if not want.startswith("L"):
        want = "L" + want
    match = [d for d in CHECKPOINTS.iterdir() if d.name.upper().startswith(want)]
    if len(match) != 1:
        sys.exit(f"no single checkpoint starts with {sys.argv[2]!r}")
    backup = paths.RUNTIME_DIR / "backups" / datetime.now().strftime("app_%H%M%S")
    shutil.copytree(APP, backup)
    shutil.rmtree(APP)
    shutil.copytree(match[0] / "trailhead_agent", APP, ignore=shutil.ignore_patterns("__pycache__"))
    print(f"app/ now matches {match[0].name}. Your previous version is in {backup}")


if __name__ == "__main__":
    main()
