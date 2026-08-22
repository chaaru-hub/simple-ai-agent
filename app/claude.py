"""
claude.py — LLM integration via Anthropic's Claude API.

Uses the official anthropic Python SDK.
Requires the ANTHROPIC_API_KEY environment variable to be set.

Environment variable:
  ANTHROPIC_API_KEY — your Anthropic API key (required).
"""

from __future__ import annotations

import os
from typing import Any

from anthropic import Anthropic

from app.prompts import build_system_prompt

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

REQUEST_TIMEOUT = 60  # seconds

# Claude vision model (same for all Claude models)
CLAUDE_VISION_MODEL = "claude-sonnet-4-20250514"

# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------

_client: Anthropic | None = None


def reset_client() -> None:
    """Reset the cached Anthropic client singleton so new API keys are picked up."""
    global _client
    _client = None


def _get_client() -> Anthropic:
    """Lazy-initialised Claude client singleton."""
    global _client
    if _client is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY environment variable is not set. "
                "Set it to your Anthropic API key in Settings or .env file."
            )
        _client = Anthropic(
            api_key=api_key,
            timeout=REQUEST_TIMEOUT,
        )
    return _client



# ---------------------------------------------------------------------------
# Response generation
# ---------------------------------------------------------------------------


def generate_response(
    user_message: str,
    model: str = "claude-sonnet-4-20250514",
    history: list[dict[str, str]] | None = None,
    system_instruction: str = "",
    image: str | None = None,
) -> str:
    """Generate a response using the Anthropic Claude API.

    Parameters
    ----------
    user_message : str
        The user's current message (clean, no prepended instructions).
    model : str
        The Claude model ID to use (e.g. ``claude-sonnet-4-20250514``).
    history : list[dict] | None
        Optional conversation history (list of {role, content} dicts).
    system_instruction : str
        An optional intent-specific instruction injected into the system
        prompt so the model understands the expected style of answer.
    image : str | None
        Optional base64-encoded image data URI. When provided, uses the
        vision-capable Sonnet model.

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

    # Build messages list
    messages: list[dict[str, Any]] = []

    # Append conversation history (user/assistant alternating)
    if history:
        # Claude expects user/assistant alternating messages -
        # we skip the system role entries from history if any
        for msg in history:
            if msg["role"] in ("user", "assistant"):
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"],
                })

    # Append the current user message — multimodal if image is present
    if image:
        if image.startswith("data:image/"):
            image = image.split(",", 1)[1]

        # Determine media type from the data URI prefix
        media_type = "image/jpeg"
        if "image/png" in image[:30]:
            media_type = "image/png"
        elif "image/webp" in image[:30]:
            media_type = "image/webp"
        elif "image/gif" in image[:30]:
            media_type = "image/gif"

        messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": user_message},
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": media_type,
                        "data": image,
                    },
                },
            ],
        })
    else:
        messages.append({"role": "user", "content": user_message})

    # Use vision model if image is present
    actual_model = CLAUDE_VISION_MODEL if image else model

    try:
        response = client.messages.create(
            model=actual_model,
            max_tokens=2048,
            temperature=0.7,
            system=system_prompt,
            messages=messages,  # type: ignore[arg-type]
        )
    except Exception as exc:
        raise RuntimeError(f"Claude API error: {exc}") from exc

    # Extract text from the response content blocks
    text_parts: list[str] = []
    for block in response.content:
        if block.type == "text":
            text_parts.append(block.text)

    return "\n".join(text_parts).strip()