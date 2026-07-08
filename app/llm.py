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

# Groq model — fast inference on Llama 3.3 70B
GROQ_MODEL = "llama-3.3-70b-versatile"

GROQ_BASE_URL = "https://api.groq.com/openai/v1"

REQUEST_TIMEOUT = 30  # seconds

# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    """Lazy-initialised Groq client singleton (OpenAI-compatible)."""
    global _client
    if _client is None:
        api_key = os.environ.get("GROQ_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY environment variable is not set. "
                "Set it to your Groq API key and restart the server."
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
    history: list[dict[str, str]] | None = None,
    system_instruction: str = "",
) -> str:
    """Generate a response using the Groq API (OpenAI-compatible).

    Parameters
    ----------
    user_message : str
        The user's current message (clean, no prepended instructions).
    history : list[dict] | None
        Optional conversation history (list of {role, content} dicts).
    system_instruction : str
        An optional intent-specific instruction injected into the system
        prompt so the model understands the expected style of answer.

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

    # Append the current user message
    messages.append({"role": "user", "content": user_message})

    try:
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,  # type: ignore[arg-type]
            max_tokens=1024,
            temperature=0.7,
            top_p=0.95,
        )
    except Exception as exc:
        raise RuntimeError(f"Groq API error: {exc}") from exc

    choice = completion.choices[0]
    text = (choice.message or {}).content or ""
    return text.strip()