import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import importlib
import urllib.error
import urllib.request
from typing import Any, Generator

try:
    from google import genai
except Exception:
    genai = None

from config import (
    LLM_PROVIDER,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OPENAI_API_KEY,
    OPENAI_MODEL,
)

SYSTEM_INSTRUCTION = (
    "You are an expert academic writing assistant specializing in helping Vietnamese university "
    "researchers write high-quality scientific papers in English. You write in formal academic "
    "English following international publication standards. You are knowledgeable about research "
    "methodology, academic citation styles, and scientific writing conventions. "
    "Always structure your output using proper Markdown headers (## for main sections, "
    "### for subsections). Be specific, rigorous, and academically sound."
)

_ACTIVE_MODEL_NAME: str | None = None
_CLIENT = None
_OPENAI_CLIENT = None


def _sdk_available() -> bool:
    return genai is not None


def _provider() -> str:
    provider = (LLM_PROVIDER or "gemini").strip().lower()
    if provider not in {"gemini", "ollama", "openai"}:
        return "gemini"
    return provider


def _get_client():
    global _CLIENT
    if _CLIENT is not None:
        return _CLIENT
    if not _sdk_available():
        raise RuntimeError(
            "Gemini SDK not installed. Install `google-genai` and restart the app."
        )
    if not GEMINI_API_KEY or GEMINI_API_KEY == "YOUR_KEY_HERE":
        raise RuntimeError("Gemini API key is not configured.")
    _CLIENT = genai.Client(api_key=GEMINI_API_KEY)
    return _CLIENT


def _get_openai_client():
    global _OPENAI_CLIENT
    if _OPENAI_CLIENT is not None:
        return _OPENAI_CLIENT
    try:
        openai_module = importlib.import_module("openai")
    except Exception as exc:
        raise RuntimeError("OpenAI SDK not installed. Install `openai` and restart the app.") from exc
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not configured.")
    _OPENAI_CLIENT = openai_module.OpenAI(api_key=OPENAI_API_KEY)
    return _OPENAI_CLIENT


def _candidate_models() -> list[str]:
    base_candidates = [
        GEMINI_MODEL,
        "gemini-2.0-flash-lite",
        "gemini-2.0-flash",
        "gemini-2.5-flash",
        "gemini-2.5-pro",
        # "gemini-flash-latest",
    ]
    candidates: list[str] = []
    for name in base_candidates:
        if not name:
            continue
        candidates.append(name)
        if not name.startswith("models/"):
            candidates.append(f"models/{name}")
    # Preserve order while deduplicating.
    return list(dict.fromkeys(candidates))


def _resolve_model_name() -> str:
    global _ACTIVE_MODEL_NAME
    if _ACTIVE_MODEL_NAME:
        return _ACTIVE_MODEL_NAME

    candidates = _candidate_models()
    try:
        client = _get_client()
        available = {
            m.name
            for m in client.models.list()
            if (
                "generateContent" in (getattr(m, "supported_actions", []) or [])
                or not getattr(m, "supported_actions", None)
            )
        }
    except Exception:
        available = set()

    if available:
        for candidate in candidates:
            if candidate in available:
                _ACTIVE_MODEL_NAME = candidate
                return _ACTIVE_MODEL_NAME

        # If none of the preferred names exist, pick any flash model first.
        flash_models = sorted(name for name in available if "flash" in name)
        if flash_models:
            _ACTIVE_MODEL_NAME = flash_models[0]
            return _ACTIVE_MODEL_NAME

        _ACTIVE_MODEL_NAME = sorted(available)[0]
        return _ACTIVE_MODEL_NAME

    # If list_models fails, fall back to the configured model.
    _ACTIVE_MODEL_NAME = candidates[0]
    return _ACTIVE_MODEL_NAME


def _generation_config() -> dict[str, Any]:
    return {
        "system_instruction": SYSTEM_INSTRUCTION,
        "temperature": 0.7,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 8192,
    }


def _gemini_generation_config() -> dict[str, Any]:
    cfg = _generation_config().copy()
    cfg.pop("top_k", None)
    return cfg


def _ollama_generate_stream(prompt: str) -> Generator[str, None, None]:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": f"{SYSTEM_INSTRUCTION}\n\n{prompt}",
        "stream": True,
        "options": {
            "temperature": 0.7,
        },
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_BASE_URL}/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                text = data.get("response", "")
                if text:
                    yield text
                if data.get("done"):
                    break
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Ollama connection error: {exc}. Make sure Ollama is running at {OLLAMA_BASE_URL}."
        ) from exc
    except Exception as exc:
        raise RuntimeError(f"Ollama error: {exc}") from exc


def _openai_generate_stream(prompt: str) -> Generator[str, None, None]:
    client = _get_openai_client()
    try:
        stream = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_INSTRUCTION},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content if chunk.choices else None
            if delta:
                yield delta
    except Exception as exc:
        raise RuntimeError(f"OpenAI API error: {exc}") from exc


def generate_text(prompt: str) -> str:
    """
    Generate text from Gemini (non-streaming). Returns the full text response.
    Raises RuntimeError on API failure.
    """
    accumulated = ""
    for chunk in generate_text_streaming(prompt):
        accumulated += chunk
    return accumulated.strip()


def generate_text_streaming(prompt: str) -> Generator[str, None, None]:
    """
    Stream text from Gemini. Yields incremental text chunks.
    Raises RuntimeError on API failure.
    """
    provider = _provider()
    if provider == "ollama":
        yield from _ollama_generate_stream(prompt)
        return
    if provider == "openai":
        yield from _openai_generate_stream(prompt)
        return

    try:
        client = _get_client()
        response = client.models.generate_content_stream(
            model=_resolve_model_name(),
            contents=prompt,
            config=_gemini_generation_config(),
        )
        for chunk in response:
            chunk_text = getattr(chunk, "text", None)
            if chunk_text:
                yield chunk_text
    except Exception as exc:
        raise RuntimeError(f"Gemini API error: {exc}") from exc


def count_tokens(text: str) -> int:
    """
    Estimate token count for a piece of text.
    Uses Gemini's count_tokens API; falls back to word-based estimate on failure.
    """
    provider = _provider()
    if provider == "gemini":
        try:
            client = _get_client()
            result = client.models.count_tokens(
                model=_resolve_model_name(),
                contents=text,
            )
            return int(getattr(result, "total_tokens", 0) or 0)
        except Exception:
            pass

    # Rough approximation: 1 token ≈ 0.75 words
    return max(1, int(len(text.split()) / 0.75))


def is_api_configured() -> bool:
    """Return True if selected provider is minimally configured."""
    provider = _provider()
    if provider == "ollama":
        return bool(OLLAMA_BASE_URL and OLLAMA_MODEL)
    if provider == "openai":
        return bool(OPENAI_API_KEY)
    return bool(GEMINI_API_KEY) and GEMINI_API_KEY != "YOUR_KEY_HERE" and _sdk_available()


def get_provider_name() -> str:
    return _provider()


def get_provider_display_name() -> str:
    provider = _provider()
    if provider == "ollama":
        return f"Ollama ({OLLAMA_MODEL})"
    if provider == "openai":
        return f"OpenAI ({OPENAI_MODEL})"
    return f"Gemini ({GEMINI_MODEL})"
