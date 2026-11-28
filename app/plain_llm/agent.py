"""Level 1: a plain Gemini call.

No tools, no documents, no memory. Just the model and one instruction.
Pick "plain_llm" in the adk web dropdown and ask it about Trailhead Supply.
It has never seen the store's manuals or policies, so it can only guess.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from google.adk.agents import LlmAgent

load_dotenv()

root_agent = LlmAgent(
    name="plain_llm",
    model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
    description="Gemini on its own, with no tools.",
    instruction="You are the support assistant for Trailhead Supply, an outdoor gear store. Answer the customer's question.",
)
