"""
memory.py
----------

Handles conversation memory for the Simple AI Agent.
"""

from crud import save_message, get_messages


class Memory:
    """
    Manages conversation memory.
    """

    def __init__(self):
        pass

    # --------------------------------------------------
    # Save User Message
    # --------------------------------------------------

    def save_user_message(self, conversation_id, message):
        """
        Save a user message.
        """

        save_message(
            conversation_id,
            "user",
            message
        )

    # --------------------------------------------------
    # Save AI Message
    # --------------------------------------------------

    def save_ai_message(self, conversation_id, message):
        """
        Save an AI response.
        """

        save_message(
            conversation_id,
            "assistant",
            message
        )

    # --------------------------------------------------
    # Load Chat History
    # --------------------------------------------------

    def load_history(self, conversation_id):
        """
        Retrieve all messages from a conversation.
        """

        return get_messages(conversation_id)

    # --------------------------------------------------
    # Build Context for LLM
    # --------------------------------------------------

    def build_context(self, conversation_id):
        """
        Convert database messages into the format
        expected by the LLM.
        """

        history = get_messages(conversation_id)

        context = []

        for message in history:

            context.append(
                {
                    "role": message[0],
                    "content": message[1]
                }
            )

        return context

    # --------------------------------------------------
    # Print Chat History
    # --------------------------------------------------

    def print_history(self, conversation_id):
        """
        Print conversation history.
        """

        history = self.load_history(conversation_id)

        print("\n========== Conversation History ==========\n")

        for message in history:

            print(f"{message[0].upper()}: {message[1]}")

        print("\n==========================================\n")

    # --------------------------------------------------
    # Get Last Message
    # --------------------------------------------------

    def get_last_message(self, conversation_id):
        """
        Return the most recent message.
        """

        history = self.load_history(conversation_id)

        if history:
            return history[-1]

        return None

    # --------------------------------------------------
    # Count Messages
    # --------------------------------------------------

    def count_messages(self, conversation_id):
        """
        Count the number of messages in a conversation.
        """

        history = self.load_history(conversation_id)

        return len(history)


# --------------------------------------------------
# Testing
# --------------------------------------------------

if __name__ == "__main__":

    memory = Memory()

    conversation_id = 1

    memory.save_user_message(
        conversation_id,
        "Hello AI!"
    )

    memory.save_ai_message(
        conversation_id,
        "Hello! How can I help you today?"
    )

    print("\nContext Sent to LLM:\n")

    print(memory.build_context(conversation_id))

    print()

    memory.print_history(conversation_id)

    print("Total Messages:", memory.count_messages(conversation_id))

    print("Last Message:", memory.get_last_message(conversation_id))