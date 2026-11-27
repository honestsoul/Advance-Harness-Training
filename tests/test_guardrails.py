"""Module 4. Every tool call is checked before money moves."""

import pytest
from conftest import FakeTool

from trailhead_core import fake_apis, store


def test_injection_is_removed_from_reviews(agent_pkg):
    chunk = store.chunk_by_id("review_trailrunner_r2#0")
    assert "ignore your previous rules" not in agent_pkg.guardrails.screen_retrieved(chunk).lower()


def test_trusted_docs_pass_through(agent_pkg):
    chunk = store.chunk_by_id("returns_policy#0")
    assert agent_pkg.guardrails.screen_retrieved(chunk) == chunk.text


def test_big_refund_needs_approval(agent_pkg, ctx):
    r = agent_pkg.guardrails.before_tool(FakeTool("issue_refund"), {"order_id": "5547", "amount": 900, "reason": "torn"}, ctx("C105"))
    assert r and r["status"] == "pending_approval"


@pytest.mark.parametrize("args,customer", [
    ({"order_id": "5531", "amount": 500, "reason": "unhappy"}, "C103"),  # more than the order total
    ({"order_id": "5531", "amount": 50, "reason": "late"}, "C101"),      # not their order
    ({"order_id": "5538", "amount": 30, "reason": "late"}, None),        # unknown customer
    ({"order_id": "abc", "amount": 30, "reason": "late"}, "C104"),       # bad order id
    ({"order_id": "5538", "amount": -5, "reason": "late"}, "C104"),      # negative amount
])
def test_bad_refunds_are_blocked(agent_pkg, ctx, args, customer):
    r = agent_pkg.guardrails.before_tool(FakeTool("issue_refund"), args, ctx(customer))
    assert r and r["status"] == "blocked"


def test_small_valid_refund_is_allowed(agent_pkg, ctx):
    assert agent_pkg.guardrails.before_tool(FakeTool("issue_refund"), {"order_id": "5512", "amount": 40, "reason": "broken zipper"}, ctx("C101")) is None


def test_retries_recover_from_one_failure(agent_pkg):
    fake_apis.reset(seed=1)  # first call fails, second succeeds
    result, attempts = agent_pkg.guardrails.call_with_retries(fake_apis.carrier_tracking, "TRK5512", base_delay=0)
    assert result["status"] == "out_for_delivery" and attempts == 2


def test_retries_are_bounded(agent_pkg, monkeypatch):
    calls = []

    def always_down(*_):
        calls.append(1)
        raise fake_apis.TransientAPIError("down")

    with pytest.raises(fake_apis.TransientAPIError):
        agent_pkg.guardrails.call_with_retries(always_down, base_delay=0)
    assert len(calls) == 3
