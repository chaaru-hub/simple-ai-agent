"""
writer.py — Output formatting and conversation history.

Manages the in-memory conversation log and provides helpers to
display responses to the user.
"""

from __future__ import annotations

import datetime
from typing import NamedTuple


class Message(NamedTuple):
    """A single turn in the conversation."""

    role: str  # "user" | "assistant"
    content: str
    timestamp: datetime.datetime


class ConversationHistory:
    """An in-memory log of the conversation so far.

    Provides append / retrieve / clear helpers so the agent can
    refer back to earlier exchanges.
    """

    def __init__(self) -> None:
        self._messages: list[Message] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def add_user(self, text: str) -> None:
        """Record the user's message."""
        self._messages.append(
            Message(
                role="user",
                content=text,
                timestamp=datetime.datetime.now(),
            )
        )

    def add_assistant(self, text: str) -> None:
        """Record the assistant's response."""
        self._messages.append(
            Message(
                role="assistant",
                content=text,
                timestamp=datetime.datetime.now(),
            )
        )

    @property
    def messages(self) -> list[Message]:
        """Return a shallow copy so callers cannot mutate the log."""
        return list(self._messages)

    @property
    def is_empty(self) -> bool:
        return len(self._messages) == 0

    def clear(self) -> None:
        """Erase the entire conversation history."""
        self._messages.clear()

    def last_n(self, n: int) -> list[Message]:
        """Return the last *n* messages (most recent last)."""
        return self._messages[-n:]

    # ------------------------------------------------------------------
    # Display helpers
    # ------------------------------------------------------------------

    @staticmethod
    def format_history(messages: list[Message]) -> str:
        """Pretty-print a list of messages for the user."""
        lines: list[str] = []
        for msg in messages:
            ts = msg.timestamp.strftime("%H:%M:%S")
            label = "🧑  You" if msg.role == "user" else "🤖  AI"
            lines.append(f"[{ts}] {label}")
            lines.append(msg.content)
            lines.append("───" * 12)
        return "\n".join(lines) if lines else "(no messages yet)"

    def display(self) -> str:
        """Return the full conversation history as a formatted string."""
        return self.format_history(self._messages)


# ---------------------------------------------------------------------------
# Print helpers (single-responsibility: display logic)
# ---------------------------------------------------------------------------


def print_separator() -> None:
    """Print a horizontal rule."""
    print("─" * 50)


def print_response(text: str) -> None:
    """Print a response block with consistent spacing."""
    print()
    print(text)
    print()