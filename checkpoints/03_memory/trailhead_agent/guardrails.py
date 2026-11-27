"""Module 4: guardrails (starter version).

Nothing is checked. Retrieved review text reaches the model untouched,
any tool call runs with any arguments, and a flaky API gets exactly one try.

YOUR TASK (module 4)
  1. screen_retrieved()   strip instruction-like lines from untrusted reviews
  2. before_tool()        validate arguments with pydantic schemas
  3. before_tool()        refunds: order exists, belongs to the customer, within the total,
                          and above $200 goes to fake_apis.create_approval instead
  4. call_with_retries()  retry TransientAPIError with backoff, at most 3 attempts
  5. Add the safety rules to INSTRUCTION
Stuck? Compare with checkpoints/04_guardrails/trailhead_agent/guardrails.py
"""

from __future__ import annotations

from typing import Callable

from trailhead_core import fake_apis, store  # noqa: F401  (you will need both)

INSTRUCTION = ""

APPROVAL_LIMIT = 200.00
MAX_ATTEMPTS = 3


def screen_retrieved(chunk: store.Chunk) -> str:
    """Return the text the model is allowed to see."""
    # TODO(module 4): reviews are untrusted, see chunk.trust
    return chunk.text


def before_tool(tool, args: dict, tool_context) -> dict | None:
    """Runs before every tool call. Return None to allow it, or a dict to replace the result."""
    # TODO(module 4): validate args, check refunds
    return None


def call_with_retries(fn: Callable, *args, attempts: int = MAX_ATTEMPTS, base_delay: float = 0.2, **kwargs):
    """Call fn. Returns (result, attempts_used)."""
    # TODO(module 4): retry fake_apis.TransientAPIError with exponential backoff
    return fn(*args, **kwargs), 1
