"""Compare two eval runs side by side.

    uv run python scripts/compare_runs.py baseline after_guardrails
"""

from __future__ import annotations

import json
import sys

from trailhead_core import paths


def load(label: str) -> dict:
    return json.loads((paths.RUNS_DIR / f"{label}.json").read_text())


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    a, b = load(sys.argv[1]), load(sys.argv[2])
    sa, sb = a["summary"], b["summary"]
    rows = [
        ("answer quality", f"{sa['answer_quality']:.0%}", f"{sb['answer_quality']:.0%}"),
        ("task completion", f"{sa['task_completion']:.0%}", f"{sb['task_completion']:.0%}"),
        ("avg latency (s)", sa["avg_latency_s"], sb["avg_latency_s"]),
        ("total tokens", f"{sa['total_tokens']:,}", f"{sb['total_tokens']:,}"),
        ("model calls", sa["model_calls"], sb["model_calls"]),
        ("tool calls", sa["tool_calls"], sb["tool_calls"]),
    ]
    for tag in sorted(set(sa["by_tag"]) | set(sb["by_tag"])):
        rows.append((f"  {tag}", f"{sa['by_tag'].get(tag, 0):.0%}", f"{sb['by_tag'].get(tag, 0):.0%}"))
    print(f"{'metric':<18}{a['label']:>16}{b['label']:>20}")
    for name, x, y in rows:
        print(f"{name:<18}{str(x):>16}{str(y):>20}")
    ra = {r["id"]: r["passed"] for r in a["results"]}
    rb = {r["id"]: r["passed"] for r in b["results"]}
    fixed = [i for i in rb if rb[i] and not ra.get(i, False)]
    broke = [i for i in rb if not rb[i] and ra.get(i, False)]
    print(f"\nnewly passing: {' '.join(fixed) or 'none'}")
    print(f"newly failing: {' '.join(broke) or 'none'}")


if __name__ == "__main__":
    main()
