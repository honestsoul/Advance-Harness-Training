"""Model-agnostic LLM configuration for Trailhead Agent Workshop.

Supports Gemini natively via Google ADK as well as any provider supported by
LiteLLM (OpenAI, Anthropic, OpenRouter, Groq, DeepSeek, Mistral, xAI, Ollama,
Azure, Bedrock, Vertex AI, and custom OpenAI-compatible endpoints).

Configuration via environment variables (or .env):
    LLM_MODEL        Model name, e.g.:
                       gemini-2.5-flash (native Gemini, default)
                       openai/gpt-4o-mini
                       anthropic/claude-sonnet-4-20250514
                       openrouter/google/gemini-2.5-flash
                       groq/llama-3.3-70b-versatile
                       ollama_chat/llama3.2
    GEMINI_MODEL     Legacy alias for LLM_MODEL (kept for backwards compatibility)
    LLM_API_KEY      Optional generic API key override for the selected model
    LLM_API_BASE     Optional custom base URL (Ollama, vLLM, LM Studio, proxies)
    <PROVIDER>_API_KEY  Standard provider key (GOOGLE_API_KEY, OPENAI_API_KEY,
                        ANTHROPIC_API_KEY, OPENROUTER_API_KEY, GROQ_API_KEY, ...)
"""

from __future__ import annotations

import os
import time
from typing import Any

from dotenv import load_dotenv

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"

# Ordered list of (env_var, default_model) used when LLM_MODEL is not explicitly set.
_PROVIDER_DEFAULTS: list[tuple[str, str]] = [
    ("GOOGLE_API_KEY", DEFAULT_GEMINI_MODEL),
    ("GEMINI_API_KEY", DEFAULT_GEMINI_MODEL),
    ("OPENAI_API_KEY", "openai/gpt-4o-mini"),
    ("ANTHROPIC_API_KEY", "anthropic/claude-sonnet-4-20250514"),
    ("OPENROUTER_API_KEY", "openrouter/openai/gpt-4o-mini"),
    ("GROQ_API_KEY", "groq/llama-3.3-70b-versatile"),
    ("DEEPSEEK_API_KEY", "deepseek/deepseek-chat"),
    ("MISTRAL_API_KEY", "mistral/mistral-small-latest"),
    ("XAI_API_KEY", "xai/grok-3-mini"),
    ("COHERE_API_KEY", "cohere_chat/command-r-plus"),
    ("TOGETHERAI_API_KEY", "together_ai/meta-llama/Llama-3.3-70B-Instruct-Turbo"),
    ("AZURE_API_KEY", "azure/gpt-4o-mini"),
]

# Maps model prefixes to the standard environment variable(s) LiteLLM reads.
_PREFIX_KEYS: dict[str, tuple[str, ...]] = {
    "gemini": ("GOOGLE_API_KEY", "GEMINI_API_KEY"),
    "openai": ("OPENAI_API_KEY",),
    "anthropic": ("ANTHROPIC_API_KEY",),
    "openrouter": ("OPENROUTER_API_KEY",),
    "groq": ("GROQ_API_KEY",),
    "deepseek": ("DEEPSEEK_API_KEY",),
    "mistral": ("MISTRAL_API_KEY",),
    "xai": ("XAI_API_KEY",),
    "cohere": ("COHERE_API_KEY", "CO_API_KEY"),
    "cohere_chat": ("COHERE_API_KEY", "CO_API_KEY"),
    "together_ai": ("TOGETHERAI_API_KEY", "TOGETHER_API_KEY"),
    "azure": ("AZURE_API_KEY",),
    "fireworks_ai": ("FIREWORKS_AI_API_KEY",),
    "perplexity": ("PERPLEXITYAI_API_KEY",),
    "bedrock": ("AWS_ACCESS_KEY_ID", "AWS_BEARER_TOKEN_BEDROCK"),
    "vertex_ai": ("GOOGLE_APPLICATION_CREDENTIALS", "VERTEXAI_PROJECT"),
}

_LOCAL_PREFIXES = ("ollama", "ollama_chat", "lm_studio", "hosted_vllm", "vllm")


def _clean_env(name: str) -> str:
    val = os.environ.get(name, "").strip()
    if not val:
        return ""
    lower = val.lower()
    if "paste" in lower or lower.startswith("your-") or lower.startswith("your_"):
        return ""
    return val


def resolve_model_name() -> str:
    """Return the configured model identifier, auto-detecting from provider keys if unset."""
    load_dotenv()
    explicit = _clean_env("LLM_MODEL") or _clean_env("GEMINI_MODEL")
    if explicit:
        return explicit
    for env_var, default_model in _PROVIDER_DEFAULTS:
        if _clean_env(env_var):
            return default_model
    return DEFAULT_GEMINI_MODEL


def is_native_gemini(model_name: str | None = None) -> bool:
    """True when the model should use ADK's native Google GenAI client."""
    load_dotenv()
    name = (model_name or resolve_model_name()).strip()
    if _clean_env("LLM_API_BASE") or _clean_env("LLM_USE_LITELLM"):
        return False
    lower = name.lower()
    if lower.startswith("gemini/"):
        return True
    return "/" not in name and lower.startswith("gemini")


def _strip_gemini_prefix(model_name: str) -> str:
    return model_name.split("/", 1)[1] if model_name.lower().startswith("gemini/") else model_name


def model_label(model: Any) -> str:
    """Return a clean string name for either a native model string or a BaseLlm instance."""
    if isinstance(model, str):
        return model
    return str(getattr(model, "model", model))


def build_model(model_name: str | None = None) -> Any:
    """Build the model argument for ADK's LlmAgent (native Gemini string or LiteLlm)."""
    load_dotenv()
    name = (model_name or resolve_model_name()).strip()
    api_key = _clean_env("LLM_API_KEY")
    api_base = _clean_env("LLM_API_BASE")

    if is_native_gemini(name):
        if api_key and not _clean_env("GOOGLE_API_KEY"):
            os.environ["GOOGLE_API_KEY"] = api_key
        elif _clean_env("GEMINI_API_KEY") and not _clean_env("GOOGLE_API_KEY"):
            os.environ["GOOGLE_API_KEY"] = _clean_env("GEMINI_API_KEY")
        return _strip_gemini_prefix(name)

    from google.adk.models.lite_llm import LiteLlm

    kwargs: dict[str, Any] = {}
    if api_key:
        kwargs["api_key"] = api_key
    if api_base:
        kwargs["api_base"] = api_base
    return LiteLlm(model=name, **kwargs)


def expected_env_vars(model_name: str | None = None) -> tuple[str, ...]:
    """Return the provider API key env var names expected for the given model."""
    name = (model_name or resolve_model_name()).strip().lower()
    if "/" in name:
        prefix = name.split("/", 1)[0]
        if prefix in _LOCAL_PREFIXES:
            return ()
        if prefix in _PREFIX_KEYS:
            return _PREFIX_KEYS[prefix]
    if name.startswith("gemini"):
        return ("GOOGLE_API_KEY", "GEMINI_API_KEY")
    if name.startswith(("gpt-", "o1", "o3", "o4", "chatgpt-")):
        return ("OPENAI_API_KEY",)
    if name.startswith("claude-"):
        return ("ANTHROPIC_API_KEY",)
    return ("LLM_API_KEY",)


def has_live_credentials(model_name: str | None = None) -> bool:
    """True if credentials (or a local endpoint) are configured for the active model."""
    load_dotenv()
    name = (model_name or resolve_model_name()).strip()
    if _clean_env("LLM_API_KEY"):
        return True
    if _clean_env("LLM_API_BASE"):
        return True
    prefix = name.split("/", 1)[0].lower() if "/" in name else ""
    if prefix in _LOCAL_PREFIXES:
        return True
    if is_native_gemini(name) and _clean_env("GOOGLE_GENAI_USE_VERTEXAI").lower() == "true":
        return bool(_clean_env("GOOGLE_CLOUD_PROJECT"))
    keys = expected_env_vars(name)
    if keys:
        return any(_clean_env(k) for k in keys)
    return any(_clean_env(k) for k, _ in _PROVIDER_DEFAULTS)


def ping_model(model_name: str | None = None) -> tuple[str, str, float]:
    """Run a tiny one-word completion against the active LLM and return (model, reply, elapsed_s)."""
    load_dotenv()
    name = (model_name or resolve_model_name()).strip()
    api_key = _clean_env("LLM_API_KEY")
    api_base = _clean_env("LLM_API_BASE")

    t0 = time.perf_counter()
    if is_native_gemini(name):
        from google import genai

        gemini_model = _strip_gemini_prefix(name)
        key = api_key or _clean_env("GOOGLE_API_KEY") or _clean_env("GEMINI_API_KEY")
        client = genai.Client(api_key=key) if key else genai.Client()
        resp = client.models.generate_content(model=gemini_model, contents="Reply with the single word ready.")
        reply = (resp.text or "").strip()
        return gemini_model, reply, time.perf_counter() - t0

    import litellm

    kwargs: dict[str, Any] = {
        "model": name,
        "messages": [{"role": "user", "content": "Reply with the single word ready."}],
        "max_tokens": 16,
    }
    if api_key:
        kwargs["api_key"] = api_key
    if api_base:
        kwargs["api_base"] = api_base
    resp = litellm.completion(**kwargs)
    reply = (resp.choices[0].message.content or "").strip()
    return name, reply, time.perf_counter() - t0
