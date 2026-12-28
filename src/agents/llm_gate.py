"""Decide whether an LLM-backed job can run without inventing a result.

Ollama is the default local backend. The hosted alternative needs
GEMINI_API_KEY or GOOGLE_API_KEY when HD_LLM_BACKEND=aistudio.
"""

import os

import requests


def _tagged(name):
    """Ollama reads "gemma4" as "gemma4:latest"."""
    return name if not name or ":" in name else f"{name}:latest"


def llm_blocker():
    """Return None when a backend is reachable, else a blocker naming the secret."""
    # The frontier tier serves every tiered job when a key is present, and it
    # needs no local model behind it, so nothing is blocked.
    if os.environ.get("ANTHROPIC_API_KEY", "").strip() and \
            os.environ.get("HD_MODEL_TIERS", "").strip().lower() not in ("0", "off", "false", "no"):
        return None
    backend = os.environ.get("HD_LLM_BACKEND", "ollama").lower()
    if backend == "aistudio":
        if os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
            return None
        return (
            "Blocked: set GEMINI_API_KEY or GOOGLE_API_KEY and HD_LLM_BACKEND=aistudio. "
            "No model output was generated."
        )
    base = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    try:
        response = requests.get(f"{base}/api/tags", timeout=3)
        if response.ok:
            models = response.json().get("models")
            model = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")
            if isinstance(models, list) and any(
                isinstance(item, dict) and _tagged(model) in (_tagged(item.get("name")), _tagged(item.get("model")))
                for item in models
            ):
                return None
            return (
                f"Blocked: Ollama does not have {model} installed. "
                f"Pull that model or set HD_AGENT_MODEL to an installed model. "
                "No model output was generated."
            )
        detail = f"HTTP {response.status_code}"
    except Exception as exc:
        detail = type(exc).__name__
    return (
        f"Blocked: Ollama is not reachable ({detail}). "
        "Set OLLAMA_BASE_URL to a running server, or set GEMINI_API_KEY "
        "(or GOOGLE_API_KEY) with HD_LLM_BACKEND=aistudio. No model output was generated."
    )
