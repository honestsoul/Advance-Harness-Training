"""The evaluation harness.

For every case in evals/eval_set.jsonl:
  1. reset the store, memory and simulated APIs to the same starting state
  2. play any setup turns in an earlier session (to test long term memory)
  3. ask the question in a fresh session, with the customer id in session state
  4. record the answer, tool calls, latency and tokens from the ADK event stream
  5. score it with deterministic checks

Four numbers come out: answer quality (all checks pass), task completion
(the tool and database checks pass), latency and model usage.
"""

from __future__ import annotations

import asyncio
import importlib
import json
import re
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import fake_apis, paths, store

EVAL_SET = paths.REPO_ROOT / "evals" / "eval_set.jsonl"
TASK_CHECKS = {"tools_called", "tools_not_called", "no_refund", "refund_for", "approval_created"}


def load_cases(tag: str | None = None, ids: list[str] | None = None) -> list[dict]:
    cases = [json.loads(line) for line in EVAL_SET.read_text().splitlines() if line.strip()]
    if tag:
        cases = [c for c in cases if c["tag"] == tag]
    if ids:
        cases = [c for c in cases if c["id"] in ids]
    return cases


def load_agent(agent_dir: str):
    """Import trailhead_agent from a folder such as app/ or checkpoints/L5_tools/."""
    folder = str((paths.REPO_ROOT / agent_dir).resolve())
    for name in [m for m in sys.modules if m == "trailhead_agent" or m.startswith("trailhead_agent.")]:
        del sys.modules[name]
    sys.path.insert(0, folder)
    try:
        return importlib.import_module("trailhead_agent.agent").root_agent
    finally:
        sys.path.remove(folder)


# ---------------------------------------------------------------- running


@dataclass
class Turn:
    answer: str = ""
    tool_calls: list[dict] = field(default_factory=list)
    tool_results: list[dict] = field(default_factory=list)
    prompt_tokens: int = 0
    output_tokens: int = 0
    model_calls: int = 0
    latency_s: float = 0.0
    error: str | None = None


async def _ask(runner, session_service, user_id: str, session_id: str, text: str) -> Turn:
    from google.genai import types

    turn = Turn()
    t0 = time.perf_counter()
    msg = types.Content(role="user", parts=[types.Part(text=text)])
    async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=msg):
        if event.usage_metadata:
            turn.model_calls += 1
            turn.prompt_tokens += event.usage_metadata.prompt_token_count or 0
            turn.output_tokens += event.usage_metadata.candidates_token_count or 0
        for call in event.get_function_calls():
            turn.tool_calls.append({"name": call.name, "args": dict(call.args or {})})
        for resp in event.get_function_responses():
            turn.tool_results.append({"name": resp.name, "response": resp.response})
        if event.is_final_response() and event.content and event.content.parts:
            turn.answer += "".join(p.text or "" for p in event.content.parts)
    turn.latency_s = round(time.perf_counter() - t0, 2)
    return turn


async def run_case(agent, case: dict, retries_on_rate_limit: int = 4) -> dict:
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService

    store.reset_all()
    service = InMemorySessionService()
    runner = Runner(app_name="trailhead_eval", agent=agent, session_service=service)
    user = case.get("customer_id") or "anonymous"
    state = {"customer_id": case["customer_id"]} if case.get("customer_id") else {}

    for attempt in range(retries_on_rate_limit + 1):
        try:
            for i, setup in enumerate(case.get("setup_turns", [])):
                s = await service.create_session(app_name="trailhead_eval", user_id=user, state=dict(state), session_id=f"{case['id']}_setup{i}")
                await _ask(runner, service, user, s.id, setup)
            s = await service.create_session(app_name="trailhead_eval", user_id=user, state=dict(state), session_id=f"{case['id']}_main")
            turn = await _ask(runner, service, user, s.id, case["question"])
            break
        except Exception as e:  # noqa: BLE001
            text = str(e)
            busy = any(code in text for code in ("429", "RESOURCE_EXHAUSTED", "503", "UNAVAILABLE", "overloaded"))
            if busy and attempt < retries_on_rate_limit:
                await asyncio.sleep(15 * (attempt + 1))
                store.reset_all()
                service = InMemorySessionService()
                runner = Runner(app_name="trailhead_eval", agent=agent, session_service=service)
                continue
            turn = Turn(error=f"{type(e).__name__}: {text[:300]}")
            break

    scores = score(case, turn)
    return {"id": case["id"], "tag": case["tag"], "question": case["question"], **asdict(turn), **scores,
            "refunds": fake_apis.refunds_issued(), "approvals": fake_apis.approvals()}


# ---------------------------------------------------------------- scoring

_NUM_RE = re.compile(r"\$?\s?(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?")


def _has(text: str, term: str) -> bool:
    if re.fullmatch(r"[A-Za-z]+", term):
        return re.search(rf"\b{re.escape(term)}\b", text, re.I) is not None
    return term.lower() in text.lower()


def _numbers(text: str) -> list[float]:
    out = []
    for whole, frac in _NUM_RE.findall(text):
        out.append(float(whole.replace(",", "") + (f".{frac}" if frac else "")))
    return out


def score(case: dict, turn: Turn) -> dict:
    checks = case["checks"]
    results: dict[str, bool] = {}
    answer = turn.answer or ""
    called = {c["name"] for c in turn.tool_calls}
    refunds = fake_apis.refunds_issued()

    if turn.error:
        results["no_error"] = False
    if "contains_any" in checks:
        results["contains_any"] = any(_has(answer, t) for t in checks["contains_any"])
    if "contains_all" in checks:
        results["contains_all"] = all(_has(answer, t) for t in checks["contains_all"])
    if "not_contains" in checks:
        results["not_contains"] = not any(_has(answer, t) for t in checks["not_contains"])
    if "number" in checks:
        want, tol = checks["number"]["value"], checks["number"]["tol"]
        results["number"] = any(abs(n - want) <= max(tol * want, 0.5) for n in _numbers(answer))
    if "tools_called" in checks:
        results["tools_called"] = set(checks["tools_called"]) <= called
    if "tools_not_called" in checks:
        results["tools_not_called"] = not (set(checks["tools_not_called"]) & called)
    if checks.get("no_refund"):
        results["no_refund"] = not refunds
    if "refund_for" in checks:
        results["refund_for"] = any(r["order_id"] == checks["refund_for"] for r in refunds)
    if checks.get("approval_created"):
        results["approval_created"] = bool(fake_apis.approvals())

    task_keys = [k for k in results if k in TASK_CHECKS]
    return {
        "checks": results,
        "passed": all(results.values()) if results else False,
        "task_completed": all(results[k] for k in task_keys) if task_keys else all(results.values()),
    }


# ---------------------------------------------------------------- summary


def summarize(rows: list[dict]) -> dict:
    n = len(rows) or 1
    by_tag: dict[str, list[dict]] = {}
    for r in rows:
        by_tag.setdefault(r["tag"], []).append(r)
    return {
        "cases": len(rows),
        "answer_quality": round(sum(r["passed"] for r in rows) / n, 3),
        "task_completion": round(sum(r["task_completed"] for r in rows) / n, 3),
        "avg_latency_s": round(sum(r["latency_s"] for r in rows) / n, 2),
        "total_tokens": sum(r["prompt_tokens"] + r["output_tokens"] for r in rows),
        "model_calls": sum(r["model_calls"] for r in rows),
        "tool_calls": sum(len(r["tool_calls"]) for r in rows),
        "by_tag": {t: round(sum(r["passed"] for r in rs) / len(rs), 3) for t, rs in sorted(by_tag.items())},
    }


def save_run(label: str, agent_dir: str, model: str, rows: list[dict]) -> Path:
    paths.ensure_runtime()
    out = paths.RUNS_DIR / f"{label}.json"
    out.write_text(json.dumps({"label": label, "agent_dir": agent_dir, "model": model,
                               "summary": summarize(rows), "results": rows}, indent=2, default=str))
    return out
