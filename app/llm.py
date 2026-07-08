"""
llm.py — LLM integration via Hugging Face Inference API.

Uses only the Python standard library (urllib) so no pip packages
are required.  Calls a free hosted model on Hugging Face — no API key
needed for basic rate-limited access.

Environment variable (optional):
  HUGGINGFACE_TOKEN — set a free HF token for higher rate limits.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from app.prompts import SYSTEM_PROMPT

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Model: instruction-tuned 7B model — good for Q&A, explanations, and code
HF_MODEL = "HuggingFaceH4/zephyr-7b-beta"

HF_API_URL = f"https://api-inference.huggingface.com/models/{HF_MODEL}"

REQUEST_TIMEOUT = 45  # seconds (first load can be slow on free tier)

# ---------------------------------------------------------------------------
# Prompt formatting
# ---------------------------------------------------------------------------

ZEPHYR_CHAT_TEMPLATE = """\
<|system|>
{system}
</s>
{history}
<|user|>
{user_message}
</s>
<|assistant|>
"""


def _format_history(history: list[dict[str, str]] | None) -> str:
    """Format conversation history into Zephyr's chat template format."""
    if not history:
        return ""

    lines: list[str] = []
    for msg in history:
        role = msg.get("role", "")
        content = msg.get("content", "")
        if role == "user":
            lines.append(f"<|user|>\n{content}\n</s>")
        elif role == "assistant":
            lines.append(f"<|assistant|>\n{content}\n</s>")
    return "\n".join(lines)


def _build_prompt(user_message: str, history: list[dict[str, str]] | None = None) -> str:
    """Build the full prompt string for the model."""
    return ZEPHYR_CHAT_TEMPLATE.format(
        system=SYSTEM_PROMPT,
        history=_format_history(history),
        user_message=user_message,
    )


# ---------------------------------------------------------------------------
# Response generation
# ---------------------------------------------------------------------------


def generate_response(user_message: str, history: list[dict[str, str]] | None = None) -> str:
    """Generate a response using the Hugging Face Inference API.

    Parameters
    ----------
    user_message : str
        The user's current message.
    history : list[dict] | None
        Optional conversation history (list of {role, content} dicts).

    Returns
    -------
    str
        The generated response text.

    Raises
    ------
    RuntimeError
        If the API is unreachable or returns an error.
    """
    prompt = _build_prompt(user_message, history)

    payload: dict[str, Any] = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 768,
            "temperature": 0.7,
            "top_p": 0.95,
            "do_sample": True,
            "return_full_text": False,
        },
    }

    data = json.dumps(payload).encode("utf-8")

    headers: dict[str, str] = {"Content-Type": "application/json"}
    token = os.environ.get("HUGGINGFACE_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(
        HF_API_URL,
        data=data,
        headers=headers,
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            result: Any = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 503:
            raise RuntimeError(
                "The AI model is waking up on Hugging Face (cold start). "
                "Please wait a moment and try again."
            )
        if e.code == 403:
            raise RuntimeError(
                "Rate limit reached on the free Hugging Face tier. "
                "Set a free HUGGINGFACE_TOKEN environment variable for higher limits, "
                "or wait a minute and retry."
            )
        raise RuntimeError(f"Hugging Face API error ({e.code}): {e.reason}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Cannot reach Hugging Face API: {e.reason}")

    # Parse the response
    if isinstance(result, list) and len(result) > 0:
        text = result[0].get("generated_text", "")
        if text:
            return text.strip()

    if isinstance(result, dict) and "error" in result:
        raise RuntimeError(f"Model error: {result['error']}")

    return str(result).strip()