"""Tests run against app/ by default. Point them elsewhere with:

    TRAILHEAD_AGENT_DIR=reference uv run pytest
"""

from __future__ import annotations

import importlib
import os
import sys
from types import SimpleNamespace

import pytest

from trailhead_core import paths, store

AGENT_DIR = os.environ.get("TRAILHEAD_AGENT_DIR", "app")
sys.path.insert(0, str(paths.REPO_ROOT / AGENT_DIR))


@pytest.fixture(autouse=True)
def fresh_store():
    store.reset_all()
    yield


@pytest.fixture
def agent_pkg():
    return SimpleNamespace(**{m: importlib.import_module(f"trailhead_agent.{m}")
                              for m in ["retrieval", "tools", "memory", "guardrails"]})


class FakeToolContext:
    """Just enough of ADK's ToolContext to call tools directly."""

    def __init__(self, customer_id: str | None = None):
        self.state = {"customer_id": customer_id} if customer_id else {}
        self.invocation_id = "test-invocation"
        self.function_call_id = "test-call"


class FakeTool:
    def __init__(self, name: str):
        self.name = name


@pytest.fixture
def ctx():
    return FakeToolContext
