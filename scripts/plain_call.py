"""Level 1: the simplest possible LLM call. One question in, one answer out.

    uv run python scripts/plain_call.py
    uv run python scripts/plain_call.py "How many days do I have to return something?"

Gemini has never seen Trailhead Supply's documents, so watch how it answers.
"""

from __future__ import annotations

import os
import sys

from dotenv import load_dotenv
from google import genai

load_dotenv()

QUESTION = "What size repair sleeve comes with the TH4471 tent?"


def main() -> None:
    question = " ".join(sys.argv[1:]) or QUESTION
    if not os.environ.get("GOOGLE_API_KEY") or "paste-your-key" in os.environ["GOOGLE_API_KEY"]:
        sys.exit("No Gemini key yet. Copy .env.example to .env and paste your key, then run this again.")
    client = genai.Client()  # reads GOOGLE_API_KEY from .env
    try:
        response = client.models.generate_content(
            model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=f"You are the support assistant for Trailhead Supply, an outdoor gear store. {question}",
        )
    except Exception as e:  # noqa: BLE001
        text = str(e)
        if any(code in text for code in ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "overloaded")):
            sys.exit(
                "Gemini is busy right now. Wait a few seconds and run it again.\n"
                "Still busy? Set GEMINI_MODEL=gemini-2.5-flash-lite in .env, "
                "or follow along with: uv run python scripts/offline_demo.py"
            )
        raise
    print(f"Q: {question}\n")
    print(f"A: {response.text}")


if __name__ == "__main__":
    main()
