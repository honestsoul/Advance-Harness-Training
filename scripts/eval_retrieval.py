"""Offline retrieval eval. No API key, no cost.

For every eval case with expect_docs, checks whether the expected document is
the top hit (hit@1) and appears in the top 3 (hit@3).

    uv run python scripts/eval_retrieval.py              # app/
    uv run python scripts/eval_retrieval.py --agent reference
"""

from __future__ import annotations

import argparse
import importlib
import sys

from trailhead_core import evaluation, paths, store


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", default="app")
    args = ap.parse_args()
    sys.path.insert(0, str(paths.REPO_ROOT / args.agent))
    retrieval = importlib.import_module("trailhead_agent.retrieval")
    cases = [c for c in evaluation.load_cases() if c.get("expect_docs")]
    hit1 = hit3 = 0
    for c in cases:
        ids = retrieval.retrieve(c["question"])
        docs = [store.chunk_by_id(i).doc_id for i in ids]
        h1 = bool(docs) and docs[0] in c["expect_docs"]
        h3 = any(d in c["expect_docs"] for d in docs[:3])
        hit1 += h1
        hit3 += h3
        print(f"{'OK ' if h1 else 'MISS'} {c['id']}  {c['question'][:55]:<55}  top: {docs[0] if docs else '-'}")
    print(f"\nhit@1 {hit1}/{len(cases)}   hit@3 {hit3}/{len(cases)}")


if __name__ == "__main__":
    main()
