"""Quick Gemini API key checker.

Usage:
  python check_gemini_key.py
  python check_gemini_key.py --prompt "Say hello in one sentence"
  python check_gemini_key.py --model gemini-1.5-flash

The script loads .env from the current folder, checks for GEMINI_API_KEY
(and also GEMNI_API_KEY as a fallback for common typo), then sends a
small prompt to verify the key can actually generate a response.
"""

from __future__ import annotations

import argparse
import os
import sys
import warnings
from typing import List, Optional, Tuple

from dotenv import load_dotenv

USING_SDK = ""
_new_client = None
_legacy_genai = None

try:
    # Preferred SDK (recommended by Google)
    from google import genai as new_genai  # type: ignore

    USING_SDK = "google.genai"
    _new_client = new_genai.Client(api_key=None)
except Exception:
    _new_client = None

if _new_client is None:
    try:
        # Legacy fallback
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FutureWarning)
            import google.generativeai as legacy_genai

        USING_SDK = "google.generativeai"
        _legacy_genai = legacy_genai
    except Exception as exc:  # pragma: no cover
        print("FAIL: Could not import a Gemini SDK")
        print(f"DETAIL: {exc}")
        print("Install one of:")
        print("  pip install google-genai")
        print("  pip install google-generativeai")
        sys.exit(2)


DEFAULT_PROMPT = "Reply with exactly: GEMINI_OK"
DEFAULT_MODELS: List[str] = [
    "gemini-2.0-flash",
    "gemini-2.5-flash",
    "gemini-2.5-pro",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate Gemini API key by sending a test prompt")
    parser.add_argument(
        "--prompt",
        default=DEFAULT_PROMPT,
        help="Prompt sent to Gemini to verify the key",
    )
    parser.add_argument(
        "--model",
        default="",
        help="Optional explicit model name. If omitted, the script will try a few defaults.",
    )
    return parser.parse_args()


def _read_api_key() -> Optional[str]:
    # Support common typo to help users who wrote GEMNI_API_KEY.
    return os.getenv("GEMINI_API_KEY") or os.getenv("GEMNI_API_KEY")


def _extract_text(response: object) -> str:
    text = getattr(response, "text", None)
    if isinstance(text, str) and text.strip():
        return text.strip()

    candidates = getattr(response, "candidates", None)
    if candidates:
        parts = getattr(candidates[0].content, "parts", []) if getattr(candidates[0], "content", None) else []
        joined = "".join(getattr(p, "text", "") for p in parts).strip()
        if joined:
            return joined

    return ""


def _normalize_model_name(name: str) -> str:
    if name.startswith("models/"):
        return name
    return f"models/{name}"


def _discover_models_new_sdk(client: object) -> List[str]:
    discovered: List[str] = []
    for model in client.models.list():
        methods = getattr(model, "supported_actions", []) or []
        name = getattr(model, "name", "")
        # In newer SDK, names are usually already like "models/gemini-...".
        if name and ("generateContent" in methods or "generate" in methods or not methods):
            discovered.append(name)
    return discovered


def _discover_models_legacy_sdk(genai_module: object) -> List[str]:
    discovered: List[str] = []
    for model in genai_module.list_models():
        methods = getattr(model, "supported_generation_methods", []) or []
        name = getattr(model, "name", "")
        if name and "generateContent" in methods:
            discovered.append(name)
    return discovered


def _build_model_list(discovered: List[str], preferred_model: str = "") -> List[str]:
    if preferred_model:
        normalized = _normalize_model_name(preferred_model)
        return [normalized, preferred_model]

    discovered_norm = [_normalize_model_name(m) for m in discovered]
    prioritized = [_normalize_model_name(m) for m in DEFAULT_MODELS]

    discovered_set = set(discovered_norm)
    head = [m for m in prioritized if m in discovered_set]
    tail = [m for m in discovered_norm if m not in set(head)]
    final_models = head + tail
    return final_models or prioritized


def _try_new_sdk(api_key: str, prompt: str, preferred_model: str = "") -> Tuple[int, Optional[Exception]]:
    from google import genai as new_genai  # type: ignore

    client = new_genai.Client(api_key=api_key)
    discovered = _discover_models_new_sdk(client)
    models_to_try = _build_model_list(discovered=discovered, preferred_model=preferred_model)

    last_error: Optional[Exception] = None
    for model_name in models_to_try:
        try:
            response = client.models.generate_content(model=model_name, contents=prompt)
            text = _extract_text(response)
            print("PASS: Gemini key is valid and prompt request succeeded.")
            print(f"SDK: {USING_SDK}")
            print(f"MODEL: {model_name}")
            print(f"PROMPT: {prompt}")
            print("RESPONSE:")
            print(text if text else "(empty response text)")
            return 0, None
        except Exception as exc:
            last_error = exc

    print("FAIL: Gemini key check failed.")
    if preferred_model:
        print(f"MODEL: {preferred_model}")
    else:
        print("MODELS_TRIED: " + ", ".join(models_to_try))
    return 1, last_error


def _try_legacy_sdk(api_key: str, prompt: str, preferred_model: str = "") -> Tuple[int, Optional[Exception]]:
    genai_module = _legacy_genai
    genai_module.configure(api_key=api_key)

    discovered = _discover_models_legacy_sdk(genai_module)
    models_to_try = _build_model_list(discovered=discovered, preferred_model=preferred_model)

    last_error: Optional[Exception] = None
    for model_name in models_to_try:
        if not model_name:
            continue
        try:
            model = genai_module.GenerativeModel(model_name=model_name)
            response = model.generate_content(prompt)
            text = _extract_text(response)
            print("PASS: Gemini key is valid and prompt request succeeded.")
            print(f"SDK: {USING_SDK}")
            print(f"MODEL: {model_name}")
            print(f"PROMPT: {prompt}")
            print("RESPONSE:")
            print(text if text else "(empty response text)")
            return 0, None
        except Exception as exc:
            last_error = exc

    print("FAIL: Gemini key check failed.")
    if preferred_model:
        print(f"MODEL: {preferred_model}")
    else:
        print("MODELS_TRIED: " + ", ".join(models_to_try))
    return 1, last_error


def try_generate(api_key: str, prompt: str, preferred_model: str = "") -> int:
    if USING_SDK == "google.genai":
        code, last_error = _try_new_sdk(api_key=api_key, prompt=prompt, preferred_model=preferred_model)
    else:
        code, last_error = _try_legacy_sdk(api_key=api_key, prompt=prompt, preferred_model=preferred_model)

    if last_error is not None:
        print(f"DETAIL: {type(last_error).__name__}: {last_error}")

    err_text = str(last_error).lower() if last_error else ""
    if "api key was reported as leaked" in err_text:
        print("HINT: This key has been blocked as leaked. Revoke it and create a new key.")
    elif "quota" in err_text or "resourceexhausted" in err_text or "429" in err_text:
        print("HINT: Key is recognized but quota is exhausted. Check billing/quota.")
    elif "permissiondenied" in err_text or "403" in err_text:
        print("HINT: Key may be restricted, disabled, or blocked.")
    elif "unauthenticated" in err_text or "401" in err_text:
        print("HINT: Invalid key. Verify GEMINI_API_KEY in your .env file.")

    return code


def main() -> int:
    args = parse_args()
    load_dotenv()

    api_key = _read_api_key()
    if not api_key:
        print("FAIL: No API key found.")
        print("DETAIL: Set GEMINI_API_KEY in your .env file.")
        print("NOTE: GEMNI_API_KEY (typo) is also supported by this script.")
        return 1

    if os.getenv("GEMNI_API_KEY") and not os.getenv("GEMINI_API_KEY"):
        print("WARN: Found GEMNI_API_KEY (typo). Prefer GEMINI_API_KEY.")

    return try_generate(api_key=api_key, prompt=args.prompt, preferred_model=args.model)


if __name__ == "__main__":
    raise SystemExit(main())
