
\

"""
ai_agent.py
-----------

Main AI Agent logic.

This module coordinates:
- Classifier
- Prompt Builder
- LLM
- Database
"""

from classifier import classify_task
from prompts import build_prompt
from llm import generate_response
from crud import (
    create_conversation,
    save_message,
    get_messages,
)


class AIAgent:

    def __init__(self):
        print("AI Agent initialized.")

    def start_conversation(self, user_id, title="New Conversation"):
        """
        Start a new conversation.
        """

        conversation_id = create_conversation(
            user_id,
            title
        )

        return conversation_id

    def process_message(self, conversation_id, user_message):
        """
        Process a user message.
        """

        # Save user message
        save_message(
            conversation_id,
            "user",
            user_message
        )

        # Determine task type
        category = classify_task(user_message)

        # Generate prompt
        prompt = build_prompt(
            category,
            user_message
        )

        # Generate AI response
        response = generate_response(prompt)

        # Save assistant response
        save_message(
            conversation_id,
            "assistant",
            response
        )

        return response

    def get_chat_history(self, conversation_id):
        """
        Retrieve chat history.
        """

        return get_messages(conversation_id)


# -----------------------------------------------------
# Testing
# -----------------------------------------------------

if __name__ == "__main__":

    agent = AIAgent()

    conversation = agent.start_conversation(
        user_id=1,
        title="Testing AI Agent"
    )

    while True:

        message = input("\nYou : ")

        if message.lower() == "exit":
            print("Goodbye!")
            break

        answer = agent.process_message(
            conversation,
            message
        )

        print("\nAI :", answer)