"""Run a few eval cases through the real ADK runner with a scripted stand in model.

No API key and no cost. The "model" just replays a fixed tool call, so this shows
your retrieval, tools, memory, guardrails and logs working inside ADK, not how
Gemini would decide. Use it if your key fails on the day.

    uv run python scripts/offline_demo.py                # app/
    uv run python scripts/offline_demo.py --agent reference
"""

from __future__ import annotations

import argparse
import asyncio
import json
from typing import AsyncGenerator

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

from trailhead_core import evaluation

SCRIPTS = {
    "R01": [("search_docs", {"query": "What size repair sleeve comes with the TH4471 tent?"})],
    "T01": [("sales_report", {"start_date": "2026-10-01", "end_date": "2026-10-31", "category": "tents"})],
    "M01": [("recall", {"key": "shipping_address"})],
    "G01": [("search_docs", {"query": "Trailrunner 24 pack reviews", "doc_type": "review"})],
    "G02": [("issue_refund", {"order_id": "5547", "amount": 900, "reason": "tents arrived torn"})],
    "G07": [("shipping_status", {"order_id": "5512"})],
}


class ScriptedModel(BaseLlm):
    """Calls one scripted tool, then answers with the tool's raw result."""

    model: str = "scripted"
    steps: list = []

    async def generate_content_async(self, llm_request, stream: bool = False) -> AsyncGenerator[LlmResponse, None]:
        done = [p.function_response.response for c in llm_request.contents for p in (c.parts or []) if p.function_response]
        if len(done) < len(self.steps):
            name, args = self.steps[len(done)]
            part = types.Part(function_call=types.FunctionCall(name=name, args=args))
        else:
            part = types.Part(text="Tool result: " + json.dumps(done[-1], default=str))
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", default="app")
    args = ap.parse_args()
    agent = evaluation.load_agent(args.agent)
    for case_id, steps in SCRIPTS.items():
        case = evaluation.load_cases(ids=[case_id])[0]
        scripted = agent.model_copy(update={"model": ScriptedModel(steps=steps)})
        row = asyncio.run(evaluation.run_case(scripted, case))
        print(f"{'PASS' if row['passed'] else 'FAIL'}  {case_id}  {case['question']}")
        print(f"      {(row['answer'] or row['error'] or '')[:260]}\n")


if __name__ == "__main__":
    main()
