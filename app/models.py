"""
models.py — SQLAlchemy ORM models for the AI Agent database.

Tables
------
User
    Represents a user of the AI agent. Currently a single default user
    is created on startup since there is no authentication system.

Conversation
    A single chat session. Each conversation belongs to a user and
    contains a list of messages.

Message
    One turn in a conversation. Roles are ``"user"`` or ``"assistant"``.
    Image attachments are stored as base64 data URIs.

How to extend:
    Add new columns to any model, then run ``init_db()`` again.
    New columns with a default value will be added automatically
    if they are nullable or have a server_default.

    For new tables, create a new class inheriting from Base and add
    a ``__tablename__``. Import it in database.py so create_all
    picks it up.
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------

class User(Base):
    """User of the AI agent.

    For now a single default user is created at startup. When
    authentication is added, this model can be linked to an auth
    provider (e.g. Supabase, OAuth).
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}')>"


# ---------------------------------------------------------------------------
# Conversation
# ---------------------------------------------------------------------------

class Conversation(Base):
    """A single chat session / conversation thread.

    Tracks the title (auto-generated from the first message) and
    timestamps so the frontend sidebar can sort by recency.
    """
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), default="New conversation", nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.created_at")

    def __repr__(self) -> str:
        return f"<Conversation(id={self.id}, title='{self.title}')>"


# ---------------------------------------------------------------------------
# Message
# ---------------------------------------------------------------------------

class Message(Base):
    """One turn in a conversation — either a user message or an AI response.

    ``role`` is ``"user"`` or ``"assistant"``.
    ``image`` stores a base64 data URI when the user attaches an image.
    ``file_name`` stores the original filename of attached images.
    """
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    role = Column(String(20), nullable=False)          # "user" | "assistant"
    content = Column(Text, nullable=False, default="")
    image = Column(Text, nullable=True)                # base64 data URI
    file_name = Column(String(255), nullable=True)     # original filename
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")

    def __repr__(self) -> str:
        return f"<Message(id={self.id}, role='{self.role}', conv_id={self.conversation_id})>"