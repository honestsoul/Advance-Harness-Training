"""Run the 40 case eval against an agent and save the results.

    uv run python scripts/run_eval.py --label baseline
    uv run python scripts/run_eval.py --label after_retrieval --tag retrieval
    uv run python scripts/run_eval.py --agent reference --label reference

Results land in runs/<label>.json. Compare two runs with compare_runs.py.
Each full run makes roughly 80 to 150 Gemini Flash calls.
"""

from __future__ import annotations

import argparse
import asyncio
import os

from dotenv import load_dotenv

from trailhead_core import evaluation

load_dotenv()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", default="app", help="folder that contains trailhead_agent/")
    ap.add_argument("--label", default="latest")
    ap.add_argument("--tag", choices=["retrieval", "tools", "memory", "guardrails", "general"])
    ap.add_argument("--ids", nargs="*", help="only these case ids, for example R01 G02")
    ap.add_argument("--pause", type=float, default=float(os.environ.get("EVAL_PAUSE_S", "0")),
                    help="seconds to wait between cases (use 6 on the free tier)")
    args = ap.parse_args()

    agent = evaluation.load_agent(args.agent)
    cases = evaluation.load_cases(args.tag, args.ids)
    rows = []

    async def go():
        for i, case in enumerate(cases, 1):
            row = await evaluation.run_case(agent, case)
            rows.append(row)
            mark = "PASS" if row["passed"] else "FAIL"
            failed = [k for k, v in row["checks"].items() if not v]
            print(f"[{i:>2}/{len(cases)}] {mark}  {case['id']}  {case['question'][:60]:<60} {row['latency_s']:>5}s  {' '.join(failed)}")
            if row.get("error"):
                print(f"        error: {row['error']}")
            if args.pause:
                await asyncio.sleep(args.pause)

    asyncio.run(go())
    s = evaluation.summarize(rows)
    path = evaluation.save_run(args.label, args.agent, agent.model, rows)
    print()
    print(f"answer quality   {s['answer_quality']:.0%}")
    print(f"task completion  {s['task_completion']:.0%}")
    print(f"avg latency      {s['avg_latency_s']}s")
    print(f"total tokens     {s['total_tokens']:,}   model calls {s['model_calls']}   tool calls {s['tool_calls']}")
    print("by tag           " + "  ".join(f"{t} {v:.0%}" for t, v in s["by_tag"].items()))
    print(f"saved            {path}")


if __name__ == "__main__":
    main()
