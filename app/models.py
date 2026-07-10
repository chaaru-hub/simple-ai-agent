"""
models.py
----------
Data models for the Simple AI Agent.
These dataclasses represent the objects used by the application.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class User:
    id: Optional[int] = None
    username: str = ""
    email: str = ""
    created_at: Optional[str] = None

@dataclass
class Conversation:
    id: Optional[int] = None
    user_id: int = 0
    title: str = ""
    created_at: Optional[str] = None

@dataclass
class Message:
    id: Optional[int] = None
    conversation_id: int = 0
    role: str = ""
    content: str = ""
    created_at: Optional[str] = None
class Task:
    id: Optional[int] = None
    conversation_id: int = 0
    prompt: str = ""
    category: str = ""
    status: str = "Pending"
    created_at: Optional[str] = None

@dataclass
class CodeHistory:
    id: Optional[int] = None
    conversation_id: int = 0
    language: str = ""
    prompt: str = ""
    generated_code: str = ""
    created_at: Optional[str] = None

if __name__ == "__main__":

    user = User(
        username="Venkey",
        email="venkey@example.com"
    )

    conversation = Conversation(
        user_id=1,
        title="My First Chat"
    )

    message = Message(
        conversation_id=1,
        role="user",
        content="What is Artificial Intelligence?"
    )

    task = Task(
        conversation_id=1,
        prompt="Explain AI",
        category="QUESTION_ANSWERING"
    )

    code = CodeHistory(
        conversation_id=1,
        language="Python",
        prompt="Write Bubble Sort",
        generated_code="def bubble_sort(arr): pass"
    )
    print(user)
    print(conversation)
    print(message)
    print(task)
    print(code)