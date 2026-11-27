"""Module 5: structured logs (finished version).

Every model turn and tool call becomes one JSON line in .runtime/logs/<session>.jsonl.
`adk web` shows the same steps visually; these logs are what you grep, diff and
assert on in pytest.
"""

from __future__ import annotations

import json
import time
from datetime import datetime

from trailhead_core import paths

_started: dict[str, float] = {}


def _write(session_id: str, record: dict) -> None:
    paths.ensure_runtime()
    record = {"ts": datetime.now().isoformat(timespec="milliseconds"), **record}
    with open(paths.LOG_DIR / f"{session_id}.jsonl", "a") as fh:
        fh.write(json.dumps(record, default=str) + "\n")


def _session(ctx) -> str:
    return ctx._invocation_context.session.id


def on_model_start(callback_context, llm_request):
    _started[f"model:{callback_context.invocation_id}"] = time.perf_counter()
    _write(_session(callback_context), {"event": "model_start", "invocation": callback_context.invocation_id,
                                        "messages": len(llm_request.contents)})
    return None


def on_model_end(callback_context, llm_response):
    t0 = _started.pop(f"model:{callback_context.invocation_id}", None)
    usage = llm_response.usage_metadata
    calls = []
    if llm_response.content and llm_response.content.parts:
        calls = [p.function_call.name for p in llm_response.content.parts if p.function_call]
    _write(_session(callback_context), {
        "event": "model_end",
        "invocation": callback_context.invocation_id,
        "latency_ms": round((time.perf_counter() - t0) * 1000) if t0 else None,
        "prompt_tokens": getattr(usage, "prompt_token_count", None),
        "output_tokens": getattr(usage, "candidates_token_count", None),
        "tool_calls_requested": calls,
    })
    return None


def on_tool_start(tool, args, tool_context):
    _started[f"tool:{tool_context.function_call_id}"] = time.perf_counter()
    _write(_session(tool_context), {"event": "tool_start", "tool": tool.name, "args": args})


def on_tool_blocked(tool, args, tool_context, response):
    _started.pop(f"tool:{tool_context.function_call_id}", None)
    _write(_session(tool_context), {"event": "tool_blocked", "tool": tool.name, "args": args, "response": response})


def on_tool_end(tool, args, tool_context, response):
    t0 = _started.pop(f"tool:{tool_context.function_call_id}", None)
    status = response.get("status") if isinstance(response, dict) else None
    _write(_session(tool_context), {
        "event": "tool_end",
        "tool": tool.name,
        "status": status,
        "latency_ms": round((time.perf_counter() - t0) * 1000) if t0 else None,
    })
