"""Offline unit tests for model-agnostic LLM resolution (trailhead_core.llm)."""

from __future__ import annotations

import json

from google.adk.models.lite_llm import LiteLlm

from trailhead_core import evaluation, llm

_ENV_VARS = [
    "LLM_MODEL",
    "GEMINI_MODEL",
    "LLM_API_KEY",
    "LLM_API_BASE",
    "LLM_USE_LITELLM",
    "GOOGLE_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_GENAI_USE_VERTEXAI",
    "GOOGLE_CLOUD_PROJECT",
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "OPENROUTER_API_KEY",
    "GROQ_API_KEY",
    "DEEPSEEK_API_KEY",
    "MISTRAL_API_KEY",
    "XAI_API_KEY",
]


def _clear_llm_env(monkeypatch):
    monkeypatch.setattr(llm, "load_dotenv", lambda *a, **kw: False)
    for var in _ENV_VARS:
        monkeypatch.delenv(var, raising=False)


def test_default_is_native_gemini(monkeypatch):
    _clear_llm_env(monkeypatch)
    assert llm.resolve_model_name() == "gemini-2.5-flash"
    assert llm.is_native_gemini()
    assert llm.build_model() == "gemini-2.5-flash"
    assert not llm.has_live_credentials()


def test_gemini_prefix_uses_native_client_by_default(monkeypatch):
    _clear_llm_env(monkeypatch)
    monkeypatch.setenv("LLM_MODEL", "gemini/gemini-2.5-pro")
    monkeypatch.setenv("GEMINI_API_KEY", "test-gem-key")
    assert llm.is_native_gemini()
    assert llm.build_model() == "gemini-2.5-pro"
    assert llm.has_live_credentials()


def test_auto_detects_openai_when_only_openai_key_set(monkeypatch):
    _clear_llm_env(monkeypatch)
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-123")
    assert llm.resolve_model_name() == "openai/gpt-4o-mini"
    assert not llm.is_native_gemini()
    model = llm.build_model()
    assert isinstance(model, LiteLlm)
    assert model.model == "openai/gpt-4o-mini"
    assert llm.has_live_credentials()


def test_anthropic_model_uses_litellm(monkeypatch):
    _clear_llm_env(monkeypatch)
    monkeypatch.setenv("LLM_MODEL", "anthropic/claude-sonnet-4-20250514")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    model = llm.build_model()
    assert isinstance(model, LiteLlm)
    assert model.model == "anthropic/claude-sonnet-4-20250514"
    assert llm.has_live_credentials()


def test_custom_openai_compatible_endpoint_passes_api_base_and_key(monkeypatch):
    _clear_llm_env(monkeypatch)
    monkeypatch.setenv("LLM_MODEL", "openai/my-local-model")
    monkeypatch.setenv("LLM_API_BASE", "http://localhost:11434/v1")
    monkeypatch.setenv("LLM_API_KEY", "local-token")
    model = llm.build_model()
    assert isinstance(model, LiteLlm)
    assert model._additional_args["api_base"] == "http://localhost:11434/v1"
    assert model._additional_args["api_key"] == "local-token"
    assert llm.has_live_credentials()


def test_ollama_works_without_api_key(monkeypatch):
    _clear_llm_env(monkeypatch)
    monkeypatch.setenv("LLM_MODEL", "ollama_chat/llama3.2")
    model = llm.build_model()
    assert isinstance(model, LiteLlm)
    assert llm.has_live_credentials()


def test_placeholder_key_is_ignored(monkeypatch):
    _clear_llm_env(monkeypatch)
    monkeypatch.setenv("GOOGLE_API_KEY", "paste-your-key-here")
    assert not llm.has_live_credentials()


def test_save_run_serializes_litellm_model_name(monkeypatch, tmp_path):
    _clear_llm_env(monkeypatch)
    monkeypatch.setattr(evaluation.paths, "RUNS_DIR", tmp_path)
    model = LiteLlm(model="openrouter/anthropic/claude-sonnet-4")
    out = evaluation.save_run("test_litellm", "app", model, [])
    payload = json.loads(out.read_text())
    assert payload["model"] == "openrouter/anthropic/claude-sonnet-4"
