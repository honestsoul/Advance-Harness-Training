"""The Trailhead Supply support and ops agent.

This file is the same in every checkpoint. It wires the five components
together. The workshop exercises live in the component files:

    (level 1 needs no file: it is the plain Gemini call, see app/plain_llm)
    retrieval.py      levels 2 and 3  RAG with vector search, then hybrid retrieval
    guardrails.py     level 4  injection screening, argument checks, approvals, retries
    tools.py          level 5  analytical tools and simulated APIs
    memory.py         level 6  persistent, scoped memory
    observability.py  level 7  structured logs, traces and evals
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from google.adk.agents import LlmAgent

from . import guardrails, memory, observability, retrieval, tools

load_dotenv()

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

BASE_INSTRUCTION = """You are the support and operations assistant for Trailhead Supply, an outdoor gear store.
You help customers and store staff with orders, products, store policies and sales numbers.

Today's date is 2026-11-26.
The current customer id is: {customer_id?}
If the customer id is empty and the request is about a specific customer, ask who they are and call set_current_customer.

Keep answers short and specific. Name the document, order or tool your answer came from.
If you could not find something, say so instead of guessing."""

INSTRUCTION = "\n\n".join(
    part
    for part in [
        BASE_INSTRUCTION,
        retrieval.INSTRUCTION,
        tools.INSTRUCTION,
        memory.INSTRUCTION,
        guardrails.INSTRUCTION,
    ]
    if part
)


def before_tool(tool, args, tool_context):
    """Log the call, then let the guardrails approve or block it."""
    observability.on_tool_start(tool, args, tool_context)
    blocked = guardrails.before_tool(tool, args, tool_context)
    if blocked is not None:
        observability.on_tool_blocked(tool, args, tool_context, blocked)
    return blocked


def after_tool(tool, args, tool_context, tool_response):
    observability.on_tool_end(tool, args, tool_context, tool_response)
    return None


root_agent = LlmAgent(
    name="trailhead_agent",
    model=MODEL,
    description="Support and operations assistant for Trailhead Supply.",
    instruction=INSTRUCTION,
    tools=[retrieval.search_docs, *tools.TOOLS, *memory.TOOLS],
    before_model_callback=observability.on_model_start,
    after_model_callback=observability.on_model_end,
    before_tool_callback=before_tool,
    after_tool_callback=after_tool,
)
