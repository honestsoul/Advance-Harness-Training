"""Module 5: structured logs (starter version).

The callbacks are wired into the agent but write nothing. `adk web` still
shows traces, but nothing lands on disk for pytest or for comparing runs.

YOUR TASK (module 5)
  Write one JSON line per event to .runtime/logs/<session_id>.jsonl with:
  model latency, prompt and output tokens, tool name, args, status and latency.
Stuck? Compare with checkpoints/05_eval/trailhead_agent/observability.py
"""

from __future__ import annotations


def on_model_start(callback_context, llm_request):
    return None


def on_model_end(callback_context, llm_response):
    return None


def on_tool_start(tool, args, tool_context):
    pass


def on_tool_blocked(tool, args, tool_context, response):
    pass


def on_tool_end(tool, args, tool_context, response):
    pass
