"""LLM interface for HD Research Agent — Gemma 4 across two backends.

Backends:
  - `ollama`   : Ollama on Jetson AGX Orin or localhost. Used by the offline
                 agent pipeline. Vision + native tool calling on `gemma4:latest`.
  - `aistudio` : Google AI Studio / Gemini API. Used by the live serverless
                 chatbot (`api/chat.py`) because Vercel can't reach the LAN
                 Jetson. Model: `gemma-4-31b-it`.

Backend is selected by env `HD_LLM_BACKEND` (default `ollama`). The same four
public entry points work on both:

  - ask(prompt, system=...) -> str
  - ask_json(prompt, system=...) -> dict          (backwards compat for pipeline)
  - ask_vision(prompt, images, system=...) -> str (multimodal)
  - ask_with_tools(prompt, tools, system=...) -> (text, tool_calls)
                                                  where tool_calls is a list of
                                                  {"name": str, "args": dict}

The pipeline imports the first two; api/chat.py uses all four. The Kaggle
notebook can import the whole module via `from src.llm import *`.

No litellm. No streaming. We hit Ollama's native /api/chat (avoiding the known
Gemma 4 tool-calling bug on Ollama's OpenAI-compatible streaming path).
"""

from __future__ import annotations

import base64
import json
import os
import re
import sys
import threading
from typing import Any

import requests


# -------- Configuration ---------------------------------------------------- #

BACKEND = os.environ.get("HD_LLM_BACKEND", "ollama").lower()

# Ollama
OLLAMA_BASE = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")

# AI Studio (Gemini API serving Gemma 4)
AISTUDIO_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY", "")
# Gemma 4 31B answers well but one call takes 35 to 50 seconds on AI Studio,
# past what a 60 second serverless function can hold. Flash-Lite is on the
# same free tier and an order of magnitude quicker to first token.
AISTUDIO_MODEL = os.environ.get("HD_AISTUDIO_MODEL", "gemini-3.5-flash-lite")
AISTUDIO_BASE = "https://generativelanguage.googleapis.com/v1beta"

# Seconds a single provider call may take when the caller names no deadline.
DEFAULT_TIMEOUT = float(os.environ.get("HD_LLM_TIMEOUT", "180"))

# Back-compat alias for callers that imported the old constant
DEFAULT_MODEL = OLLAMA_MODEL


# -------- Helpers ---------------------------------------------------------- #

def _image_to_b64(image: Any) -> str:
    """Accept bytes, a base64 string, or a filesystem path; return base64 string."""
    if isinstance(image, bytes):
        return base64.b64encode(image).decode("ascii")
    if isinstance(image, str):
        if os.path.exists(image):
            with open(image, "rb") as f:
                return base64.b64encode(f.read()).decode("ascii")
        # Assume already a base64 string (strip data: URL prefix if present)
        if image.startswith("data:"):
            return image.split(",", 1)[1]
        return image
    raise TypeError(f"unsupported image type: {type(image)}")


def _detect_image_mime(b64_str: str) -> str:
    """Return the MIME type by sniffing the magic bytes at the start of the
    decoded image. Falls back to image/png if the bytes don't match a known
    format (Gemini API tolerates a mismatched hint better for PNG than JPEG)."""
    try:
        head = base64.b64decode((b64_str or "")[:32], validate=False)[:12]
    except Exception:
        return "image/png"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if head.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "image/webp"
    if head.startswith(b"GIF8"):
        return "image/gif"
    if head.startswith(b"BM"):
        return "image/bmp"
    return "image/png"


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()


# -------- Ollama backend --------------------------------------------------- #

def _ollama_chat(messages: list[dict], temperature: float = 0.3,
                 tools: list[dict] | None = None, model: str | None = None,
                 timeout: float | None = None) -> dict:
    """POST to Ollama /api/chat. Non-streaming. Returns the response JSON."""
    payload: dict[str, Any] = {
        "model": model or OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature},
    }
    if tools:
        payload["tools"] = tools
    resp = requests.post(f"{OLLAMA_BASE}/api/chat", json=payload,
                         timeout=timeout or DEFAULT_TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def _ollama_ask(prompt: str, system: str = "", temperature: float = 0.3,
                model: str | None = None, history: list[dict] | None = None,
                timeout: float | None = None) -> str:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.extend(dict(turn) for turn in (history or []))
    messages.append({"role": "user", "content": prompt})
    data = _ollama_chat(messages, temperature=temperature, model=model, timeout=timeout)
    return data["message"]["content"].strip()


def _ollama_vision(prompt: str, images: list[Any], system: str = "",
                   temperature: float = 0.3, model: str | None = None,
                   history: list[dict] | None = None) -> str:
    """Ollama vision via /api/chat. The user message carries `images` (base64)."""
    b64_images = [_image_to_b64(im) for im in images]
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.extend(dict(turn) for turn in (history or []))
    messages.append({"role": "user", "content": prompt, "images": b64_images})
    data = _ollama_chat(messages, temperature=temperature, model=model)
    return data["message"]["content"].strip()


def _ollama_tools(prompt: str, tools: list[dict], system: str = "",
                  temperature: float = 0.3, model: str | None = None,
                  history: list[dict] | None = None, timeout: float | None = None
                  ) -> tuple[str, list[dict]]:
    """Ollama native tool calling. Returns (text, tool_calls)."""
    # Ollama tool format: [{"type": "function", "function": {name, description, parameters}}]
    ollama_tools = [{"type": "function", "function": t} for t in tools]
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.extend(dict(turn) for turn in (history or []))
    messages.append({"role": "user", "content": prompt})
    data = _ollama_chat(messages, temperature=temperature,
                        tools=ollama_tools, model=model, timeout=timeout)
    msg = data.get("message", {})
    text = (msg.get("content") or "").strip()
    raw_calls = msg.get("tool_calls", []) or []
    calls = []
    for c in raw_calls:
        fn = c.get("function", {})
        args = fn.get("arguments", {})
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except json.JSONDecodeError:
                args = {}
        calls.append({"name": fn.get("name", ""), "args": args})
    return text, calls


# -------- AI Studio backend ------------------------------------------------ #

class IncompleteResponseError(RuntimeError):
    """The provider did not return a complete, publishable response."""


def _aistudio_generate(contents: list[dict], system: str = "",
                       temperature: float = 0.3, tools: list[dict] | None = None,
                       model: str | None = None, timeout: float | None = None,
                       max_output_tokens: int | None = None) -> dict:
    """POST to Gemini API generateContent. Returns the raw response JSON."""
    if not AISTUDIO_KEY:
        raise RuntimeError("GEMINI_API_KEY not set")
    url = f"{AISTUDIO_BASE}/models/{model or AISTUDIO_MODEL}:generateContent"
    payload: dict[str, Any] = {
        "contents": contents,
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_output_tokens
                               or int(os.environ.get("HD_MAX_OUTPUT_TOKENS", "2048")),
        },
    }
    if system:
        # Gemma models on AI Studio do not all support systemInstruction;
        # Place policy ahead of all history, including assistant-first history.
        contents = list(contents)
        policy = {"text": f"[System]\n{system}\n\n[User]\n"}
        if contents and contents[0].get("role") == "user":
            first = dict(contents[0])
            first["parts"] = [policy, *first["parts"]]
            contents[0] = first
        else:
            contents.insert(0, {"role": "user", "parts": [policy]})
        payload["contents"] = contents
    if tools:
        payload["tools"] = [{"functionDeclarations": tools}]
    resp = requests.post(url, json=payload, timeout=timeout or DEFAULT_TIMEOUT,
                         headers={"Content-Type": "application/json",
                                  "x-goog-api-key": AISTUDIO_KEY})
    resp.raise_for_status()
    return resp.json()


def _aistudio_text_from_response(data: dict) -> str:
    """Extract completed answer text, excluding provider-marked thoughts."""
    cands = data.get("candidates") or []
    if not cands:
        return ""
    if cands[0].get("finishReason") not in (None, "STOP"):
        raise IncompleteResponseError("Provider did not complete its response")
    parts = cands[0].get("content", {}).get("parts", []) or []
    return "".join(p.get("text", "") for p in parts if "text" in p and not p.get("thought")).strip()


def _aistudio_calls_from_response(data: dict) -> list[dict]:
    """Extract function calls from candidates[0].content.parts[*].functionCall."""
    cands = data.get("candidates") or []
    if not cands:
        return []
    parts = cands[0].get("content", {}).get("parts", []) or []
    calls = []
    for p in parts:
        if p.get("thought"):
            continue
        fc = p.get("functionCall")
        if fc:
            calls.append({"name": fc.get("name", ""), "args": fc.get("args", {}) or {}})
    # Fallback: some Gemma deployments emit a textual tool-use protocol like
    # ```tool_code\n<name>(<args>)\n``` — parse if no structured call.
    if not calls:
        text = _aistudio_text_from_response(data)
        for m in re.finditer(r"```tool_code\s*\n([\w_]+)\((.*?)\)\s*\n```", text, re.DOTALL):
            name = m.group(1)
            args_src = m.group(2).strip()
            args: dict = {}
            for kv in re.finditer(r"(\w+)\s*=\s*(\"[^\"]*\"|\d+|true|false|null)", args_src):
                k = kv.group(1)
                v: Any = kv.group(2)
                if v.startswith('"'):
                    v = v[1:-1]
                elif v in ("true", "false"):
                    v = (v == "true")
                elif v == "null":
                    v = None
                else:
                    try:
                        v = int(v)
                    except ValueError:
                        pass
                args[k] = v
            calls.append({"name": name, "args": args})
    return calls


def _aistudio_history(history: list[dict] | None) -> list[dict]:
    return [{"role": "model" if turn["role"] == "assistant" else "user",
             "parts": [{"text": turn["content"]}]} for turn in (history or [])]


def _aistudio_ask(prompt: str, system: str = "", temperature: float = 0.3,
                  model: str | None = None, history: list[dict] | None = None,
                  timeout: float | None = None) -> str:
    contents = _aistudio_history(history) + [{"role": "user", "parts": [{"text": prompt}]}]
    data = _aistudio_generate(contents, system=system, temperature=temperature, model=model,
                              timeout=timeout)
    return _aistudio_text_from_response(data)


def _aistudio_vision(prompt: str, images: list[Any], system: str = "",
                     temperature: float = 0.3, model: str | None = None,
                     history: list[dict] | None = None) -> str:
    parts: list[dict] = [{"text": prompt}]
    for im in images:
        b64 = _image_to_b64(im)
        # Detect the real format from the bytes — the upstream UI accepts
        # PNG, JPEG, and WebP, so hard-coding image/png would corrupt JPG/WebP
        # uploads in Gemini's image parser.
        mime = _detect_image_mime(b64)
        parts.append({"inlineData": {"mimeType": mime, "data": b64}})
    contents = _aistudio_history(history) + [{"role": "user", "parts": parts}]
    data = _aistudio_generate(contents, system=system, temperature=temperature, model=model)
    return _aistudio_text_from_response(data)


def _aistudio_tools(prompt: str, tools: list[dict], system: str = "",
                    temperature: float = 0.3, model: str | None = None,
                    history: list[dict] | None = None, timeout: float | None = None,
                    max_output_tokens: int | None = None) -> tuple[str, list[dict]]:
    contents = _aistudio_history(history) + [{"role": "user", "parts": [{"text": prompt}]}]
    data = _aistudio_generate(contents, system=system, temperature=temperature,
                              tools=tools, model=model, timeout=timeout,
                              max_output_tokens=max_output_tokens)
    text = _aistudio_text_from_response(data)
    calls = _aistudio_calls_from_response(data)
    return text, calls


# -------- Anthropic (Claude) backend -------------------------------------- #

# Claude is the frontier tier. It is only ever reached when ANTHROPIC_API_KEY
# is set, so a machine without a key behaves exactly as this module did before.
#
# Three API rules this backend has to respect, from the Claude platform docs:
#   - temperature is rejected on the current models, so it is never sent.
#   - thinking is always on and configured through output_config.effort, so the
#     thinking parameter is omitted entirely.
#   - the system prompt is cached, because the hub sends the same long prompt
#     on every call and a cache read is a twentieth of the input price.

CLAUDE_MAX_TOKENS = int(os.environ.get("HD_CLAUDE_MAX_TOKENS", "8000"))

_claude_client: Any = None
_claude_lock = threading.Lock()


class RefusalError(RuntimeError):
    """The provider's safety classifier declined the request."""


def _claude() -> Any:
    """One shared SDK client. Imported lazily so the module works without it."""
    global _claude_client
    with _claude_lock:
        if _claude_client is None:
            import anthropic  # imported here: not installed on every machine
            _claude_client = anthropic.Anthropic(
                max_retries=int(os.environ.get("HD_CLAUDE_RETRIES", "2")),
            )
        return _claude_client


def _claude_system(system: str) -> list[dict] | None:
    """System prompt as a cached block. Stable text first is the whole point."""
    if not system:
        return None
    return [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]


def _claude_user_content(prompt: str, images: list[Any] | None) -> Any:
    if not images:
        return prompt
    blocks: list[dict] = []
    for im in images:
        b64 = _image_to_b64(im)
        blocks.append({"type": "image", "source": {
            "type": "base64", "media_type": _detect_image_mime(b64), "data": b64}})
    blocks.append({"type": "text", "text": prompt})
    return blocks


def _claude_messages(prompt: str, history: list[dict] | None,
                     images: list[Any] | None) -> list[dict]:
    messages = [{"role": turn["role"], "content": turn["content"]}
                for turn in (history or [])
                if turn.get("role") in ("user", "assistant")]
    messages.append({"role": "user", "content": _claude_user_content(prompt, images)})
    return messages


def _claude_usage(response: Any) -> dict[str, int]:
    usage = getattr(response, "usage", None)
    if usage is None:
        return {}
    out: dict[str, int] = {}
    for field in ("input_tokens", "output_tokens",
                  "cache_creation_input_tokens", "cache_read_input_tokens"):
        value = getattr(usage, field, None)
        if isinstance(value, int):
            out[field] = value
    return out


def _claude_create(*, model: str, messages: list[dict], system: str,
                   tools: list[dict] | None, effort: str | None,
                   max_tokens: int | None, timeout: float | None) -> Any:
    """One Messages request, with the refusal fallback where it is supported."""
    client = _claude()
    if timeout:
        client = client.with_options(timeout=timeout)

    kwargs: dict[str, Any] = {
        "model": model,
        "max_tokens": max_tokens or CLAUDE_MAX_TOKENS,
        "messages": messages,
    }
    system_blocks = _claude_system(system)
    if system_blocks:
        kwargs["system"] = system_blocks
    if effort:
        kwargs["output_config"] = {"effort": effort}
    if tools:
        # Shared tool shape -> Anthropic's. strict keeps the arguments schema-valid
        # without forcing a call, which the current models reject.
        kwargs["tools"] = [{
            "name": t["name"],
            "description": t.get("description", ""),
            "input_schema": t.get("parameters") or {"type": "object", "properties": {}},
        } for t in tools]

    # A safety decline otherwise just stops the turn. On Opus the API can re-run
    # the same request on another model inside the same call; if the beta is not
    # available to this account the request is retried plainly.
    if model.startswith("claude-opus-"):
        try:
            return client.beta.messages.create(
                betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs)
        except Exception as exc:  # beta unavailable, bad request on the beta, etc.
            if type(exc).__name__ not in ("BadRequestError", "NotFoundError", "PermissionDeniedError"):
                raise
    return client.messages.create(**kwargs)


def _claude_ask(prompt: str, system: str = "", model: str = "claude-haiku-5-5",
                history: list[dict] | None = None, timeout: float | None = None,
                effort: str | None = None, images: list[Any] | None = None,
                max_tokens: int | None = None, tier: str = "default",
                label: str = "") -> str:
    text, _calls = _claude_tools(prompt, [], system=system, model=model,
                                 history=history, timeout=timeout, effort=effort,
                                 images=images, max_tokens=max_tokens,
                                 tier=tier, label=label)
    return text


def _claude_tools(prompt: str, tools: list[dict], system: str = "",
                  model: str = "claude-haiku-5-5", history: list[dict] | None = None,
                  timeout: float | None = None, effort: str | None = None,
                  images: list[Any] | None = None, max_tokens: int | None = None,
                  tier: str = "default", label: str = "") -> tuple[str, list[dict]]:
    """(Text + optional tool schemas) -> (text, tool_calls). Usage is recorded."""
    response = _claude_create(model=model, messages=_claude_messages(prompt, history, images),
                              system=system, tools=tools or None, effort=effort,
                              max_tokens=max_tokens, timeout=timeout)

    try:
        from model_router import record  # type: ignore
    except ImportError:  # pragma: no cover - import path differs under Vercel
        from src.model_router import record  # type: ignore
    record(tier, "anthropic", getattr(response, "model", model) or model,
           _claude_usage(response), label=label)

    stop = getattr(response, "stop_reason", None)
    if stop == "refusal":
        details = getattr(response, "stop_details", None)
        raise RefusalError(f"Provider declined this request ({getattr(details, 'category', None)})")
    if stop == "schema_enforcement_failed":
        raise IncompleteResponseError("Provider output never matched the schema")

    text_parts, calls = [], []
    for block in getattr(response, "content", []) or []:
        kind = getattr(block, "type", "")
        if kind == "text":
            text_parts.append(block.text)
        elif kind == "tool_use":
            args = block.input
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {}
            calls.append({"name": block.name, "args": args if isinstance(args, dict) else {}})
    return "".join(text_parts).strip(), calls


# -------- Tier dispatch ---------------------------------------------------- #

def _run_tier(tier: str, *, prompt: str, system: str, tools: list[dict] | None,
              history: list[dict] | None, images: list[Any] | None,
              temperature: float, timeout: float | None,
              max_output_tokens: int | None, label: str) -> tuple[str, list[dict]]:
    """Walk a tier's candidates until one answers.

    A candidate that fails is logged over, not raised, because the point of the
    chain is that the hub keeps working when a hosted provider is down or out
    of quota. The last candidate's failure does raise: silence would be worse
    than an error for a pipeline that writes published pages.
    """
    try:
        from model_router import chain  # type: ignore
    except ImportError:  # pragma: no cover
        from src.model_router import chain  # type: ignore

    candidates = chain(tier)
    last_error: Exception | None = None
    for index, candidate in enumerate(candidates):
        is_last = index == len(candidates) - 1
        try:
            if candidate.backend == "anthropic":
                return _claude_tools(prompt, tools or [], system=system,
                                     model=candidate.model, history=history,
                                     timeout=timeout, effort=candidate.effort,
                                     images=images, max_tokens=max_output_tokens,
                                     tier=tier, label=label)
            if candidate.backend == "aistudio":
                model = candidate.model or None
                if images:
                    return _aistudio_vision(prompt, images, system=system,
                                            temperature=temperature, model=model,
                                            history=history), []
                if tools:
                    return _aistudio_tools(prompt, tools, system=system,
                                           temperature=temperature, model=model,
                                           history=history, timeout=timeout,
                                           max_output_tokens=max_output_tokens)
                return _aistudio_ask(prompt, system=system, temperature=temperature,
                                     model=model, history=history, timeout=timeout), []
            # ollama
            model = candidate.model or None
            if images:
                return _ollama_vision(prompt, images, system=system,
                                      temperature=temperature, model=model,
                                      history=history), []
            if tools:
                return _ollama_tools(prompt, tools, system=system,
                                     temperature=temperature, model=model,
                                     history=history, timeout=timeout)
            return _ollama_ask(prompt, system=system, temperature=temperature,
                               model=model, history=history, timeout=timeout), []
        except RefusalError:
            raise  # a decline is an answer about the request, not a broken backend
        except Exception as exc:
            last_error = exc
            if is_last:
                raise
            print(f"[llm] {tier}: {candidate.backend} "
                  f"{candidate.model or ''} failed ({type(exc).__name__}), trying next",
                  file=sys.stderr)
    raise last_error or RuntimeError(f"no backend available for tier {tier}")


# -------- Public entry points (backend-agnostic) -------------------------- #

def ask(prompt: str, system: str = "", model: str | None = None,
        temperature: float = 0.3, history: list[dict] | None = None,
        timeout: float | None = None, tier: str | None = None,
        label: str = "") -> str:
    """Text → text. History is caller-validated user/assistant text context.

    `timeout` bounds this one provider call, so a caller working to a deadline
    (the serverless chat has 60 seconds) can fail soft with what it already
    has instead of being cut off mid-request.

    `tier` picks the routing tier ("triage", "synthesis", "judge"). Without it
    the call goes to HD_LLM_BACKEND exactly as before.
    """
    if tier and not model:
        text, _ = _run_tier(tier, prompt=prompt, system=system, tools=None,
                            history=history, images=None, temperature=temperature,
                            timeout=timeout, max_output_tokens=None, label=label)
        return text
    if BACKEND == "aistudio":
        return _aistudio_ask(prompt, system=system, temperature=temperature, model=model,
                             history=history, timeout=timeout)
    return _ollama_ask(prompt, system=system, temperature=temperature, model=model,
                       history=history, timeout=timeout)


# Compatibility entry points used by the published EXP-013 through EXP-022
# runners. Keep them as thin delegates so all experiments use the same backend.
def chat(prompt: str, system: str = "", temperature: float = 0.3) -> str:
    return ask(prompt, system=system, temperature=temperature)


def ask_llm(prompt: str, system: str = "", temperature: float = 0.3) -> str:
    return ask(prompt, system=system, temperature=temperature)


def get_llm_response(prompt: str) -> str:
    return ask(prompt)


class _ExperimentClient:
    def chat(self, prompt: str, system: str = "") -> str:
        return ask(prompt, system=system)


def get_llm_client() -> _ExperimentClient:
    return _ExperimentClient()


def ask_json(prompt: str, system: str = "", model: str | None = None,
             tier: str | None = None, label: str = "") -> dict:
    """Text → parsed JSON. Kept for backwards compatibility with the pipeline."""
    sys_with_json = (system or "") + "\nYou MUST respond with valid JSON only. No markdown, no explanation."
    text = ask(prompt, system=sys_with_json, model=model, temperature=0.1,
               tier=tier, label=label)
    return json.loads(_strip_code_fence(text))


def ask_vision(prompt: str, images: list[Any], system: str = "",
               model: str | None = None, temperature: float = 0.3,
               history: list[dict] | None = None, tier: str | None = None,
               label: str = "") -> str:
    """(Text + images) → text. images can be bytes, base64 strings, or file paths."""
    if tier and not model:
        text, _ = _run_tier(tier, prompt=prompt, system=system, tools=None,
                            history=history, images=images, temperature=temperature,
                            timeout=None, max_output_tokens=None, label=label)
        return text
    if BACKEND == "aistudio":
        return _aistudio_vision(prompt, images, system=system,
                                temperature=temperature, model=model, history=history)
    return _ollama_vision(prompt, images, system=system,
                          temperature=temperature, model=model, history=history)


def ask_with_tools(prompt: str, tools: list[dict], system: str = "",
                   model: str | None = None, temperature: float = 0.3,
                   history: list[dict] | None = None, timeout: float | None = None,
                   max_output_tokens: int | None = None, tier: str | None = None,
                   label: str = "") -> tuple[str, list[dict]]:
    """(Text + tool schemas) → (text, tool_calls).

    `tools` is a list of function declarations in the shared shape:
        {"name": "search_papers",
         "description": "...",
         "parameters": {"type": "object", "properties": {...}, "required": [...]}}

    Returns final text and a list of tool calls the model wants run:
        [{"name": "search_papers", "args": {"query": "ASO huntingtin"}}, ...]
    The caller is responsible for executing the tools and (optionally) feeding
    the results back via a follow-up `ask()` call to compose the final answer.
    """
    if tier and not model:
        return _run_tier(tier, prompt=prompt, system=system, tools=tools,
                         history=history, images=None, temperature=temperature,
                         timeout=timeout, max_output_tokens=max_output_tokens,
                         label=label)
    if BACKEND == "aistudio":
        return _aistudio_tools(prompt, tools, system=system,
                               temperature=temperature, model=model, history=history,
                               timeout=timeout, max_output_tokens=max_output_tokens)
    return _ollama_tools(prompt, tools, system=system,
                         temperature=temperature, model=model, history=history,
                         timeout=timeout)
