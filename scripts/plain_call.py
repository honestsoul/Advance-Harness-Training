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
    client = genai.Client()  # reads GOOGLE_API_KEY from .env
    response = client.models.generate_content(
        model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=f"You are the support assistant for Trailhead Supply, an outdoor gear store. {question}",
    )
    print(f"Q: {question}\n")
    print(f"A: {response.text}")


if __name__ == "__main__":
    main()
