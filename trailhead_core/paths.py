"""Where things live on disk."""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(os.environ.get("TRAILHEAD_REPO", Path(__file__).resolve().parents[1]))
DATA_DIR = REPO_ROOT / "data"
DOCS_DIR = DATA_DIR / "docs"
RUNTIME_DIR = Path(os.environ.get("TRAILHEAD_RUNTIME", REPO_ROOT / ".runtime"))
STORE_DB = RUNTIME_DIR / "store.db"
MEMORY_DB = RUNTIME_DIR / "memory.db"
CHROMA_DIR = RUNTIME_DIR / "chroma"
LOG_DIR = RUNTIME_DIR / "logs"
RUNS_DIR = REPO_ROOT / "runs"


def ensure_runtime() -> None:
    for d in (RUNTIME_DIR, LOG_DIR, RUNS_DIR):
        d.mkdir(parents=True, exist_ok=True)
