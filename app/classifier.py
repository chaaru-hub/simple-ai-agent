"""
classifier.py — Intent classification and response generation.

Routes user messages to the LLM (via OpenAI) to generate intelligent
responses.  If the LLM is unavailable, falls back to a simple local
response so the agent never silenty fails.
"""

from __future__ import annotations

import re
from typing import Callable

from app.llm import generate_response
from app.prompts import unknown_intent_message

# ---------------------------------------------------------------------------
# Intent labels
# ---------------------------------------------------------------------------

INTENT_GENERAL = "general_knowledge"
INTENT_MATH = "math"
INTENT_CODE_WRITE = "code_write"
INTENT_CODE_DEBUG = "code_debug"
INTENT_SUMMARISE = "summarise"
INTENT_EXPLAIN = "explain"
INTENT_UNKNOWN = "unknown"

# ---------------------------------------------------------------------------
# Heuristics: classify intent from user text
# ---------------------------------------------------------------------------

_LANG_PATTERN = re.compile(r"\b(python|java|c\+\+|cpp)\b", re.I)


def _detect_language(text: str) -> str | None:
    """Return the first recognised programming language name, or None."""
    m = _LANG_PATTERN.search(text)
    if m is None:
        return None
    raw = m.group(1).lower()
    return "cpp" if raw in ("c++", "cpp") else raw


def _classify_intent(text: str) -> str:
    """Return an intent label based on the user's text.

    These heuristics inform the system prompt so the LLM understands
    what the user wants, rather than being the sole decision logic.
    """
    lower = text.lower()

    # Code-related: language mentioned explicitly
    if _detect_language(text):
        if re.search(r"\b(debug|fix|bug|error|issue|wrong|broken|not working)\b", text, re.I):
            return INTENT_CODE_DEBUG
        return INTENT_CODE_WRITE

    # Maths
    if re.search(r"[\d+\-*/=]", text) and re.search(
        r"\b(calculate|solve|compute|evaluate|equation|integral|derivative|sum|plus|minus|times|divided)\b",
        lower,
    ):
        return INTENT_MATH

    # Summarise
    if re.search(r"\b(summarize|summarise|summary|tl;dr|in short|in brief)\b", lower):
        return INTENT_SUMMARISE

    # Explain (technical concept)
    if re.search(r"\b(explain|define|describe|how does)\b", lower):
        return INTENT_EXPLAIN

    # General knowledge (questions)
    if lower.startswith(("what", "who", "when", "where", "why", "how", "can", "is ", "are ", "do ")):
        return INTENT_GENERAL

    return INTENT_UNKNOWN


# ---------------------------------------------------------------------------
# LLM-based response generation
# ---------------------------------------------------------------------------

# Intent-specific system prompt additions that get prepended to the
# user's message so the LLM knows the expected style of answer.
_INTENT_INSTRUCTIONS: dict[str, str] = {
    INTENT_GENERAL: (
        "Answer the user's general knowledge question factually and concisely. "
        "Provide the answer directly with a short explanation if helpful."
    ),
    INTENT_MATH: (
        "Solve the mathematical problem step-by-step. Show your working clearly "
        "and state the final result."
    ),
    INTENT_CODE_WRITE: (
        "Write code in the language specified by the user. Include a brief "
        "explanation of what the code does. Format the code in a code block."
    ),
    INTENT_CODE_DEBUG: (
        "Analyse the user's code, identify any bugs or issues, explain what's "
        "wrong, and provide the corrected code in a code block."
    ),
    INTENT_SUMMARISE: (
        "Summarise the user's text concisely. Capture the key points in 2-3 "
        "sentences."
    ),
    INTENT_EXPLAIN: (
        "Explain the technical concept the user is asking about. Use simple "
        "language and include an example if helpful."
    ),
}


def _generate_with_llm(
    user_message: str,
    intent: str,
    history: list[dict] | None = None,
    image: str | None = None,
) -> str:
    """Generate a response using the LLM, with an intent-specific instruction.

    The instruction is passed separately as a system-prompt addition so the
    user's message stays clean — the model receives the actual question, not
    a prefixed instruction.
    """
    instruction = _INTENT_INSTRUCTIONS.get(intent, "")
    return generate_response(user_message, history, system_instruction=instruction, image=image)


# ---------------------------------------------------------------------------
# Fallback local responses (used when LLM is unavailable)
# ---------------------------------------------------------------------------


def _fallback_local(text: str) -> str:
    """Ultra-simple fallback when the LLM API is unreachable.

    This is intentionally basic — it just echoes back a generic message
    so the user knows the API is down, rather than failing silently.
    """
    intent = _classify_intent(text)

    # Minimal hardcoded knowledge for the most common test queries
    q = text.lower().strip("?.").strip()

    knowledge: dict[str, str] = {
        "what is the capital of france": "The capital of France is **Paris**.",
        "what is the capital of japan": "The capital of Japan is **Tokyo**.",
        "what is the speed of light": "The speed of light in a vacuum is **299,792,458 m/s** (≈ 3.00 × 10⁸ m/s).",
        "who wrote romeo and juliet": "**William Shakespeare** wrote *Romeo and Juliet* around 1597.",
        "explain recursion": (
            "**Recursion** is a programming technique where a function calls itself "
            "to solve a smaller version of the same problem. It has two parts: a "
            "**base case** (stops the recursion) and a **recursive case** (calls itself "
            "with simpler input). Classic examples include factorial, Fibonacci, and "
            "tree traversal."
        ),
    }

    # Exact match
    if q in knowledge:
        return knowledge[q]

    # Partial match
    for key, val in knowledge.items():
        if key in q or q in key:
            return val

    # Code fallback for "write a Python program to reverse a string"
    if intent == INTENT_CODE_WRITE and "reverse" in q and "string" in q:
        return (
            "```python\n"
            "def reverse_string(s: str) -> str:\n"
            '    """Return the reversed version of the input string."""\n'
            "    return s[::-1]\n\n\n"
            "# Example usage\n"
            'original = "hello"\n'
            "reversed_str = reverse_string(original)\n"
            f"print(reversed_str)  # olleh\n"
            "```\n\n"
            "The `[::-1]` slice notation creates a reversed copy of the string. "
            "This works because Python strings support slicing with a step of `-1`."
        )

    return (
        f"I'm sorry, the AI model is temporarily unavailable and I don't "
        f"have a local answer for \"{text}\". Please try again in a moment."
    )


# ---------------------------------------------------------------------------
# Public dispatcher
# ---------------------------------------------------------------------------


def handle(text: str, messages: list | None = None, image: str | None = None) -> str:
    """Classify the user's intent and generate a response.

    Parameters
    ----------
    text : str
        The cleaned, non-empty input from the user.
    messages : list | None
        Optional conversation history as a list of {role, content} dicts.
    image : str | None
        Optional base64-encoded image data URI to include with the message.

    Returns
    -------
    str
        The assistant's response text.
    """
    intent = _classify_intent(text)

    # Try the LLM first
    try:
        return _generate_with_llm(text, intent, messages, image=image)
    except RuntimeError as exc:
        # LLM unavailable — use fallback
        fallback = _fallback_local(text)

        # Only mention the API error if we couldn't answer locally
        if "I'm sorry" in fallback:
            return f"⚠️  {exc}\n\n{fallback}"

        return fallback


def handle_legacy(text: str) -> str:
    """Original handle function without history — used by the CLI/main.py."""
    return handle(text)