"""
main.py — Entry point for the Simple AI Agent.

Runs the interactive chat loop: read input → classify → respond → repeat.
All I/O lives here so the other modules stay pure (no side effects).
"""

from __future__ import annotations

import sys

from app.classifier import handle_legacy as handle
from app.prompts import HELP_TEXT, WELCOME_MESSAGE, empty_input_message
from app.reader import is_exit_command, parse_input
from app.writer import ConversationHistory, print_response, print_separator


def main() -> None:
    """Run the interactive chat session.

    The loop:
      1. Shows the welcome message.
      2. Reads user input.
      3. Validates and classifies it.
      4. Generates and displays a response.
      5. Records the exchange in the conversation history.
      6. Repeats until the user types /exit, /quit, or /bye.
    """
    history = ConversationHistory()

    print(WELCOME_MESSAGE)

    while True:
        try:
            raw = input("🧑  You > ").strip()
        except (EOFError, KeyboardInterrupt):
            # Handle Ctrl+D / Ctrl+C gracefully
            print("\n\n👋  Goodbye!")
            sys.exit(0)

        parsed = parse_input(raw)

        # --- Empty input ---
        if parsed.is_empty:
            print_response(empty_input_message())
            continue

        # --- Commands ---
        if parsed.is_command:
            cmd = parsed.command or ""
            if is_exit_command(cmd):
                print_response("👋  Goodbye! Feel free to come back anytime.")
                break
            if cmd == "help":
                print_response(HELP_TEXT)
                continue
            if cmd == "clear":
                history.clear()
                print_response("🧹  Conversation history cleared.")
                continue
            if cmd == "history":
                output = history.display()
                print_response("📜  Conversation History\n\n" + output)
                continue

            # Unknown command — treat as plain text
            pass

        # --- Generate response ---
        user_text = parsed.text if parsed.is_command else parsed.raw
        if not user_text:
            print_response(empty_input_message())
            continue

        # Record user message
        history.add_user(user_text)

        # Classify and respond
        response = handle(user_text)

        # Record and display response
        history.add_assistant(response)
        print_response(response)
        print_separator()


if __name__ == "__main__":
    main()