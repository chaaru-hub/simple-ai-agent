"""
reader.py — Input validation and sanitisation.

Responsible for:
- Stripping whitespace / normalising input.
- Detecting empty input.
- Detecting commands (/help, /exit, etc.).
"""

from __future__ import annotations

import re
from typing import NamedTuple


class ParsedInput(NamedTuple):
    """Result of parsing a user's raw input line."""

    raw: str
    """The exact string the user typed (stripped)."""

    text: str
    """Cleaned text (lowercased, extra whitespace collapsed)."""

    is_empty: bool
    """True when the input is blank or only whitespace."""

    is_command: bool
    """True when the input starts with '/'."""

    command: str | None
    """The command name without the slash, or None."""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def parse_input(raw: str) -> ParsedInput:
    """Validate and normalise a single line of user input.

    Parameters
    ----------
    raw : str
        Raw input from the user.

    Returns
    -------
    ParsedInput
        A structured representation of the input.
    """
    stripped = raw.strip()
    if not stripped:
        return ParsedInput(
            raw=raw,
            text="",
            is_empty=True,
            is_command=False,
            command=None,
        )

    # Collapse multiple spaces / tabs into one
    cleaned = re.sub(r"\s+", " ", stripped)

    is_command = cleaned.startswith("/")
    command: str | None = None
    text = cleaned

    if is_command:
        parts = cleaned.split(maxsplit=1)
        command = parts[0].lstrip("/").lower()
        text = parts[1] if len(parts) > 1 else ""

    return ParsedInput(
        raw=stripped,
        text=text,
        is_empty=False,
        is_command=is_command,
        command=command,
    )


def is_exit_command(command: str | None) -> bool:
    """Return True when *command* signals session exit."""
    return command in ("exit", "quit", "bye")