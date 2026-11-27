"""Run this before the workshop. It checks everything you need, in order.

    uv run python scripts/check_env.py
"""

from __future__ import annotations

import os
import sys
import time

from dotenv import load_dotenv

OK, BAD = "  ok ", "  !! "
load_dotenv()
problems = 0


def report(ok: bool, msg: str, fix: str = "") -> None:
    global problems
    print((OK if ok else BAD) + msg)
    if not ok:
        problems += 1
        if fix:
            print("       fix: " + fix)


def main() -> None:
    print("1. Python")
    report(sys.version_info >= (3, 11), f"Python {sys.version.split()[0]}", "use Python 3.11, 3.12 or 3.13")

    print("2. Packages")
    for mod in ["google.adk", "litellm", "chromadb", "rank_bm25", "pandas", "pydantic", "pytest"]:
        try:
            __import__(mod)
            report(True, mod)
        except ImportError:
            report(False, mod, "run: uv sync")

    print("3. Store data and vector index")
    try:
        from trailhead_core import store

        store.reset_all()
        n = store.vector_collection().count()
        report(n > 0, f"{n} chunks indexed", "run: uv run python scripts/prepare.py")
    except Exception as e:  # noqa: BLE001
        report(False, f"store setup failed: {e}", "run: uv run python scripts/prepare.py")

    print("4. LLM access")
    from trailhead_core import llm

    model = llm.resolve_model_name()
    backend = "native Gemini" if llm.is_native_gemini(model) else "LiteLLM"
    has_creds = llm.has_live_credentials(model)
    expected = " / ".join(llm.expected_env_vars(model)) or "local endpoint"
    report(
        has_creds,
        f"model={model} ({backend}), credentials configured",
        f"copy .env.example to .env and set {expected} (or LLM_API_KEY) and LLM_MODEL",
    )
    if has_creds:
        try:
            used_model, reply, elapsed = llm.ping_model(model)
            report(True, f"{used_model} answered '{reply}' in {elapsed:.1f}s")
        except Exception as e:  # noqa: BLE001
            report(
                False,
                f"{model} call failed: {str(e)[:200]}",
                "check your API key and LLM_MODEL in .env (see .env.example for provider formats)",
            )

    print()
    print("All set. See you at the workshop." if problems == 0 else f"{problems} problem(s) to fix before the workshop.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
