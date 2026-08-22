"""
llm.py — LLM integration via Groq (OpenAI-compatible API).

Uses the official openai Python package pointed at Groq's endpoint.
Requires the GROQ_API_KEY environment variable to be set.

Environment variable:
  GROQ_API_KEY — your Groq API key (required).
"""

from __future__ import annotations

import os
from typing import Any

from openai import OpenAI

from app.prompts import build_system_prompt

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Groq model — fast inference on Llama 3.3 70B (text), or Llama 3.2 11B Vision (multimodal)
GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_VISION_MODEL = "llama-3.2-11b-vision-preview"

GROQ_BASE_URL = "https://api.groq.com/openai/v1"

REQUEST_TIMEOUT = 30  # seconds

# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------

_client: OpenAI | None = None


def reset_client() -> None:
    """Reset the cached Groq client singleton so new API keys are picked up."""
    global _client
    _client = None


def _get_client() -> OpenAI:
    """Lazy-initialised Groq client singleton (OpenAI-compatible)."""
    global _client
    if _client is None:
        api_key = os.environ.get("GROQ_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY environment variable is not set. "
                "Set it to your Groq API key in Settings or .env file."
            )
        _client = OpenAI(
            api_key=api_key,
            base_url=GROQ_BASE_URL,
            timeout=REQUEST_TIMEOUT,
        )
    return _client



# ---------------------------------------------------------------------------
# Response generation
# ---------------------------------------------------------------------------


def generate_response(
    user_message: str,
    model: str = "llama-3.3-70b-versatile",
    history: list[dict[str, str]] | None = None,
    system_instruction: str = "",
    image: str | None = None,
) -> str:
    """Generate a response using the Groq API (OpenAI-compatible).

    Parameters
    ----------
    user_message : str
        The user's current message (clean, no prepended instructions).
    model : str
        The Groq model name to use (default: ``llama-3.3-70b-versatile``).
    history : list[dict] | None
        Optional conversation history (list of {role, content} dicts).
    system_instruction : str
        An optional intent-specific instruction injected into the system
        prompt so the model understands the expected style of answer.
    image : str | None
        Optional base64-encoded image data URI (e.g. ``data:image/png;base64,...``).
        When provided, the vision model is used and the user message is sent
        as a multimodal content array.

    Returns
    -------
    str
        The generated response text.

    Raises
    ------
    RuntimeError
        If the API key is missing, the API is unreachable, or returns an error.
    """
    client = _get_client()

    system_prompt = build_system_prompt(system_instruction)

    messages: list[dict[str, str]] = [
        {"role": "system", "content": system_prompt},
    ]

    # Append conversation history (already in {role, content} format)
    if history:
        messages.extend(history)

    # Append the current user message — multimodal if image is present
    if image:
        # Strip the data URI prefix to get the raw base64
        if image.startswith("data:image/"):
            image = image.split(",", 1)[1]

        messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": user_message},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{image}"},
                },
            ],
        })
    else:
        messages.append({"role": "user", "content": user_message})

    # Use vision model override if an image is attached
    actual_model = GROQ_VISION_MODEL if image else model

    try:
        completion = client.chat.completions.create(
            model=actual_model,
            messages=messages,  # type: ignore[arg-type]
            max_tokens=1024,
            temperature=0.7,
            top_p=0.95,
        )
    except Exception as exc:
        err_str = str(exc)
        if "model_not_found" in err_str or "404" in err_str or "does not exist" in err_str:
            # Fallback to general available models on this key
            fallback_models = ["groq/compound", "openai/gpt-oss-120b", "llama-3.1-8b-instant"]
            for fb in fallback_models:
                if fb == actual_model:
                    continue
                try:
                    completion = client.chat.completions.create(
                        model=fb,
                        messages=messages,  # type: ignore[arg-type]
                        max_tokens=1024,
                        temperature=0.7,
                        top_p=0.95,
                    )
                    choice = completion.choices[0]
                    text = (choice.message or {}).content or ""
                    return text.strip()
                except Exception:
                    continue
        raise RuntimeError(f"Groq API error: {exc}") from exc


    choice = completion.choices[0]
    text = (choice.message or {}).content or ""
    return text.strip()