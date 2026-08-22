"""
classifier.py — Intent classification and response generation.

Routes user messages to either Groq (via OpenAI-compatible API) or
Claude (via Anthropic API) based on the selected model.
If the LLM is unavailable, falls back to a simple local response so
the agent never silently fails.
"""

from __future__ import annotations

import re
from typing import Callable

from app.llm import generate_response as groq_generate
from app.claude import generate_response as claude_generate
from app.prompts import unknown_intent_message

# ---------------------------------------------------------------------------
# Model routing
# ---------------------------------------------------------------------------

_PROVIDERS: dict[str, Callable] = {
    "groq": groq_generate,
    "claude": claude_generate,
}

# Maps frontend model IDs to actual Groq model names
_GROQ_MODEL_MAP: dict[str, str] = {
    "llama-3.3-70b": "llama-3.3-70b-versatile",
    "llama-3.2-11b-vision": "llama-3.2-11b-vision-preview",
    "llama-3.1-8b": "llama-3.1-8b-instant",
    "mixtral-8x7b": "mixtral-8x7b-32768",
    "groq-llama": "llama-3.3-70b-versatile",
    "llama": "llama-3.3-70b-versatile",
}

# Maps Claude short names to full model IDs
_CLAUDE_MODEL_MAP: dict[str, str] = {
    "sonnet": "claude-sonnet-4-20250514",
    "haiku": "claude-3-5-haiku-20241022",
    "opus": "claude-opus-4-20250514",
}


def _get_provider(model_id: str) -> tuple[Callable, str]:
    """Resolve a model ID to a (handler, raw_model_name) tuple."""
    # Direct Groq model mapping
    if model_id in _GROQ_MODEL_MAP:
        return _PROVIDERS["groq"], _GROQ_MODEL_MAP[model_id]
    # Legacy groq- prefixed IDs
    if model_id.startswith("groq-"):
        short = model_id[len("groq-"):]
        raw = _GROQ_MODEL_MAP.get(short, short)
        if raw == "llama" or not raw:
            raw = "llama-3.3-70b-versatile"
        return _PROVIDERS["groq"], raw
    # Claude models
    if model_id.startswith("claude-"):
        short = model_id[len("claude-"):]
        full_model = _CLAUDE_MODEL_MAP.get(short, f"claude-{short}")
        return _PROVIDERS["claude"], full_model
    # Fallback: default Groq model
    return _PROVIDERS["groq"], "llama-3.3-70b-versatile"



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


_LANG_PATTERN = re.compile(r"\b(python|java|c\+\+|cpp)\b", re.I)


def _detect_language(text: str) -> str | None:
    """Return the first recognised programming language name, or None."""
    m = _LANG_PATTERN.search(text)
    if m is None:
        return None
    raw = m.group(1).lower()
    return "cpp" if raw in ("c++", "cpp") else raw


def _classify_intent(text: str) -> str:
    """Return an intent label based on the user's text."""
    lower = text.lower()
    if _detect_language(text):
        if re.search(r"\b(debug|fix|bug|error|issue|wrong|broken|not working)\b", text, re.I):
            return INTENT_CODE_DEBUG
        return INTENT_CODE_WRITE
    if re.search(r"[\d+\-*/=]", text) and re.search(
        r"\b(calculate|solve|compute|evaluate|equation|integral|derivative|sum|plus|minus|times|divided)\b",
        lower,
    ):
        return INTENT_MATH
    if re.search(r"\b(summarize|summarise|summary|tl;dr|in short|in brief)\b", lower):
        return INTENT_SUMMARISE
    if re.search(r"\b(explain|define|describe|how does)\b", lower):
        return INTENT_EXPLAIN
    if lower.startswith(("what", "who", "when", "where", "why", "how", "can", "is ", "are ", "do ")):
        return INTENT_GENERAL
    return INTENT_UNKNOWN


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
    model_id: str = "groq-llama",
    history: list[dict] | None = None,
    image: str | None = None,
) -> str:
    """Generate a response using the selected LLM provider."""
    provider_fn, model_name = _get_provider(model_id)
    instruction = _INTENT_INSTRUCTIONS.get(intent, "")
    return provider_fn(
        user_message,
        model=model_name,
        history=history,
        system_instruction=instruction,
        image=image,
    )


def _fallback_local(text: str) -> str:
    """Fallback response generator when the cloud LLM API is unreachable."""
    intent = _classify_intent(text)
    q = text.lower().strip("?.").strip()

    # Common greetings
    if q in ("hi", "hello", "hey", "greetings", "good morning", "good afternoon", "good evening", "hi there", "hello there"):
        return (
            "Hello! I am your AI Agent assistant. How can I help you today? "
            "(Note: Cloud AI model is currently offline or unconfigured, so I am running in local fallback mode)."
        )

    if q in ("who are you", "what are you", "what is your name"):
        return "I am Simple AI Agent, a flexible conversational AI assistant."

    if q in ("how are you", "how are you doing", "how's it going"):
        return "I'm doing well, thank you! How can I assist you today?"

    if q in ("help", "what can you do"):
        return (
            "I can answer general questions, assist with mathematical calculations, "
            "write and debug code, and analyze images! Enter your API key in Settings to unlock full LLM capabilities."
        )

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

    if q in knowledge:
        return knowledge[q]
    for key, val in knowledge.items():
        if key in q or q in key:
            return val

    # Basic arithmetic evaluation for simple math expressions like "2+2", "10 / 2", "5 * 6"
    if intent == INTENT_MATH or re.match(r"^[\d\s+\-*/().]+$", q):
        try:
            # Safe subset evaluation using ast
            import ast, operator
            operators = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
                         ast.Div: operator.truediv, ast.USub: operator.neg, ast.UAdd: operator.pos}

            def eval_expr(node):
                if isinstance(node, ast.Num):
                    return node.n
                elif isinstance(node, ast.BinOp):
                    return operators[type(node.op)](eval_expr(node.left), eval_expr(node.right))
                elif isinstance(node, ast.UnaryOp):
                    return operators[type(node.op)](eval_expr(node.operand))
                else:
                    raise TypeError(node)

            result = eval_expr(ast.parse(q, mode='eval').body)
            return f"The result of `{q}` is **{result}**."
        except Exception:
            pass

    if intent == INTENT_CODE_WRITE and "reverse" in q and "string" in q:
        return (
            "```python\n"
            "def reverse_string(s: str) -> str:\n"
            '    """Return the reversed version of the input string."""\n'
            "    return s[::-1]\n\n\n"
            "# Example usage\n"
            'original = "hello"\n'
            "reversed_str = reverse_string(original)\n"
            "print(reversed_str)  # olleh\n"
            "```\n\n"
            "The `[::-1]` slice notation creates a reversed copy of the string. "
            "This works because Python strings support slicing with a step of `-1`."
        )

    return (
        f"I'm sorry, the AI cloud model is temporarily unavailable and I don't "
        f"have a local answer stored for \"{text}\". Please check your API key in Settings."
    )


def handle(
    text: str,
    model_id: str = "groq-llama",
    messages: list | None = None,
    image: str | None = None,
) -> str:
    """Classify the user's intent and generate a response."""
    intent = _classify_intent(text)
    try:
        return _generate_with_llm(text, intent, model_id=model_id, history=messages, image=image)
    except RuntimeError as exc:
        err_msg = str(exc)
        fallback = _fallback_local(text)

        if "401" in err_msg or "invalid_api_key" in err_msg.lower() or "Invalid API Key" in err_msg:
            return (
                "⚠️ **Invalid Groq API Key**\n\n"
                "The Groq API key configured in `.env` is invalid or expired.\n\n"
                "**How to fix this:**\n"
                "1. Get a free API key at [console.groq.com/keys](https://console.groq.com/keys)\n"
                "2. Click the **Settings ⚙️** icon in the UI header/sidebar and enter your new key.\n\n"
                f"--- \n*Local Fallback:* {fallback}"
            )
        elif "GROQ_API_KEY" in err_msg:
            return (
                "⚠️ **Groq API Key Missing**\n\n"
                "No Groq API key is set.\n\n"
                "**How to fix this:**\n"
                "1. Get a free API key at [console.groq.com/keys](https://console.groq.com/keys)\n"
                "2. Click the **Settings ⚙️** icon in the UI header/sidebar and enter your new key.\n\n"
                f"--- \n*Local Fallback:* {fallback}"
            )

        if "I'm sorry" in fallback:
            return f"⚠️ {err_msg}\n\n{fallback}"
        return fallback



def handle_legacy(text: str) -> str:
    """Original handle function without history — used by the CLI/main.py."""
    return handle(text)