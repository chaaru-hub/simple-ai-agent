"""
crud.py
-------

This module contains CRUD (Create, Read, Update, Delete)
operations for the Simple AI Agent database.
"""

from database import get_connection

def add_user(username, email):
    """
    Add a new user to the database.

    Returns:
        int: Newly created user ID.
    """

    conn = get_connection()

    if conn is None:
        return None

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users(username, email)
            VALUES (?, ?)
        """, (username, email))

        conn.commit()

        return cursor.lastrowid

    except Exception as e:
        print(f"Error adding user: {e}")
        return None

    finally:
        conn.close()
def create_conversation(user_id, title):
    """
    Create a new conversation.

    Returns:
        int: Conversation ID.
    """

    conn = get_connection()

    if conn is None:
        return None

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO conversations(user_id, title)
            VALUES (?, ?)
        """, (user_id, title))

        conn.commit()

        return cursor.lastrowid

    except Exception as e:
        print(f"Error creating conversation: {e}")
        return None

    finally:
        conn.close()

def save_message(conversation_id, role, content):
    """
    Save a chat message.
    """

    conn = get_connection()

    if conn is None:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO messages(conversation_id, role, content)
            VALUES (?, ?, ?)
        """, (
            conversation_id,
            role,
            content
        ))

        conn.commit()

    except Exception as e:
        print(f"Error saving message: {e}")

    finally:
        conn.close()


def get_messages(conversation_id):
    """
    Get all messages from a conversation.
    """

    conn = get_connection()

    if conn is None:
        return []

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT role,
                   content,
                   created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY created_at ASC
        """, (conversation_id,))

        return cursor.fetchall()

    except Exception as e:
        print(f"Error retrieving messages: {e}")
        return []

    finally:
        conn.close()
def save_task(conversation_id, prompt, category, status):
    """
    Save a task.
    """

    conn = get_connection()

    if conn is None:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO tasks(
                conversation_id,
                prompt,
                category,
                status
            )
            VALUES (?, ?, ?, ?)
        """, (
            conversation_id,
            prompt,
            category,
            status
        ))

        conn.commit()

    except Exception as e:
        print(f"Error saving task: {e}")

    finally:
        conn.close()

def save_generated_code(conversation_id,
                        language,
                        prompt,
                        generated_code):
    """
    Save generated code.
    """

    conn = get_connection()

    if conn is None:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO code_history(
                conversation_id,
                language,
                prompt,
                generated_code
            )
            VALUES (?, ?, ?, ?)
        """, (
            conversation_id,
            language,
            prompt,
            generated_code
        ))

        conn.commit()

    except Exception as e:
        print(f"Error saving generated code: {e}")

    finally:
        conn.close()

def delete_conversation(conversation_id):

    conn = get_connection()

    if conn is None:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM conversations
            WHERE id = ?
        """, (conversation_id,))

        conn.commit()

    except Exception as e:
        print(f"Error deleting conversation: {e}")

    finally:
        conn.close()
if __name__ == "__main__":

    user_id = add_user(
        "Venkey",
        "venkey@example.com"
    )

    if user_id:

        conversation_id = create_conversation(
            user_id,
            "My First Chat"
        )
        save_message(
            conversation_id,
            "user",
            "What is Artificial Intelligence and machine learning?"
        )

        save_message(
            conversation_id,
            "assistant",
            "Artificial Intelligence is the simulation of human intelligence by machines."
        )

        save_task(
            conversation_id,
            "Explain AI",
            "QUESTION_ANSWERING",
            "Completed"
        )
        save_generated_code(
            conversation_id,
            "Python",
            "Write a factorial program",
            "def factorial(n): return 1 if n==0 else n*factorial(n-1)"
        )
        print("DATABASE CRUD operations completed successfully!")