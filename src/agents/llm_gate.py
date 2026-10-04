"""Decide whether an LLM-backed job can run without inventing a result.

Ollama is the default local backend. The hosted alternative needs
GEMINI_API_KEY or GOOGLE_API_KEY when HD_LLM_BACKEND=aistudio.
"""

import os

import requests


def llm_blocker():
    """Return None when a backend is reachable, else a blocker naming the secret."""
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
            return None
        detail = f"HTTP {response.status_code}"
    except Exception as exc:
        detail = type(exc).__name__
    return (
        f"Blocked: Ollama is not reachable at {base} ({detail}). "
        "Set OLLAMA_BASE_URL to a running server, or set GEMINI_API_KEY "
        "(or GOOGLE_API_KEY) with HD_LLM_BACKEND=aistudio. No model output was generated."
    )
