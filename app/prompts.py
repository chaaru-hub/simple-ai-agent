"""
prompts.py — System prompts and response templates.

All prompt templates live here so they can be tuned without touching
business logic.  Each template is a callable that accepts the relevant
input and returns a formatted string.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# System prompt builder
# ---------------------------------------------------------------------------

def build_system_prompt(intent_instruction: str = "") -> str:
    """Build the system prompt with an optional intent-specific instruction.

    Parameters
    ----------
    intent_instruction : str
        An extra instruction describing the style/format the answer should
        follow (e.g. "Answer factually and concisely.").

    Returns
    -------
    str
        The full system prompt for the LLM.
    """
    base = (
        "You are a helpful, knowledgeable AI assistant. You can:\n"
        "- Answer general knowledge questions.\n"
        "- Solve mathematical problems step by step.\n"
        "- Write, explain, and debug Python, Java, and C++ code.\n"
        "- Summarise text passages.\n"
        "- Explain technical concepts in simple terms.\n\n"
        "Be concise but thorough.  When writing code include a brief "
        "explanation.  When debugging point out the issue and show the fix."
    )

    if intent_instruction:
        return f"{base}\n\n{intent_instruction}"

    return base

# ---------------------------------------------------------------------------
# Welcome message
# ---------------------------------------------------------------------------
WELCOME_MESSAGE = """\
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Welcome to NativelyAI — Simple AI Agent
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

I can help you with:
  🔹 General knowledge & factual questions
  🔹 Mathematical problem solving
  🔹 Writing, explaining & debugging code (Python / Java / C++)
  🔹 Text summarisation
  🔹 Technical concept explanations

Type your question below, or type /help to see these options again.
Type /exit or /quit to end the session.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

# ---------------------------------------------------------------------------
# Help text
# ---------------------------------------------------------------------------
HELP_TEXT = """\
Commands:
  /help       — Show this help message
  /clear      — Clear conversation history
  /history    — Show conversation history
  /exit, /quit — End the session
"""

# ---------------------------------------------------------------------------
# Per-category response templates
# ---------------------------------------------------------------------------


def general_knowledge_response(question: str, answer: str) -> str:
    """Format a general-knowledge answer."""
    return f"""\
📖  General Knowledge
────────────────────────────────────────
Q: {question}

{answer}
"""


def math_response(problem: str, steps: list[str], result: str) -> str:
    """Format a step-by-step maths solution."""
    steps_block = "\n".join(f"  Step {i+1}. {s}" for i, s in enumerate(steps))
    return f"""\
🧮  Mathematics
────────────────────────────────────────
Problem: {problem}

{steps_block}

Result: {result}
"""


def code_response(
    language: str,
    task: str,
    code: str,
    explanation: str,
) -> str:
    """Format a code-writing response."""
    return f"""\
💻  Code — {language}
────────────────────────────────────────
Task: {task}

```{language}
{code}
```

{explanation}
"""


def code_debug_response(
    language: str,
    buggy_code: str,
    issue: str,
    fixed_code: str,
) -> str:
    """Format a debugging response."""
    return f"""\
🐛  Debug — {language}
────────────────────────────────────────
Original code:
```{language}
{buggy_code}
```

Issue: {issue}

Fixed code:
```{language}
{fixed_code}
```
"""


def summarise_response(original: str, summary: str) -> str:
    """Format a summarisation response."""
    # Truncate the original for display if too long
    display = original if len(original) <= 300 else original[:297] + "..."
    return f"""\
📝  Summary
────────────────────────────────────────
Original ({len(original)} chars):
"{display}"

Summary:
{summary}
"""


def explain_response(concept: str, explanation: str) -> str:
    """Format an explanation response."""
    return f"""\
💡  Explanation
────────────────────────────────────────
Concept: {concept}

{explanation}
"""


# ---------------------------------------------------------------------------
# Error / edge-case messages
# ---------------------------------------------------------------------------

def empty_input_message() -> str:
    """Prompt shown when the user submits blank input."""
    return "⚠️  You didn't type anything. Try asking a question or type /help."


def unknown_intent_message() -> str:
    """Fallback when the classifier cannot determine the intent."""
    return (
        "🤔  I'm not quite sure what you need. Try asking a factual question,\n"
        "    a maths problem, or ask me to write / explain some code."
    )


def code_language_not_supported(language: str) -> str:
    """Message for unsupported programming languages."""
    return (
        f"⚠️  I currently support Python, Java, and C++. "
        f"'{language}' isn't in that list — but I can try! "
        "Just mention the language more clearly."
    )