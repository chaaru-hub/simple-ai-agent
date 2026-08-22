"""
crud.py — CRUD (Create, Read, Delete) operations for the database.

These functions provide a clean separation between the API layer
(api.py) and the database layer. Each function handles one logical
operation with proper error handling.

How to extend:
    Add a new function for each new database operation. Keep them
    focused — one function, one operation. Use the session factory
    from ``app.database.get_db``.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.models import User, Conversation, Message


# ---------------------------------------------------------------------------
# User helpers
# ---------------------------------------------------------------------------

def get_or_create_default_user(db: Session) -> User:
    """Return the default user, creating one if none exists.

    Since the frontend has no auth flow yet, a single "Default User"
    account is created on startup. All conversations belong to this user.

    The hashed password is a dummy value (not used for login).
    """
    user = db.query(User).filter(User.username == "default").first()
    if user is None:
        from app.auth import hash_password
        user = User(
            username="default",
            email="default@local",
            hashed_password=hash_password("default-password-not-used"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def create_user(db: Session, username: str, hashed_password: str, email: Optional[str] = None) -> User:
    """Create a new user with hashed password.

    Parameters
    ----------
    db : Session
        Active database session.
    username : str
        Unique username.
    hashed_password : str
        bcrypt-hashed password string.
    email : str | None
        Optional email address.

    Returns
    -------
    User
        The newly created user.
    """
    user = User(username=username, hashed_password=hashed_password, email=email)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Look up a user by username.

    Parameters
    ----------
    db : Session
        Active database session.
    username : str
        The username to search for.

    Returns
    -------
    User | None
        The matching user, or None.
    """
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Look up a user by their primary key.

    Parameters
    ----------
    db : Session
        Active database session.
    user_id : int
        The user's ID.

    Returns
    -------
    User | None
        The matching user, or None.
    """
    return db.query(User).filter(User.id == user_id).first()


# ---------------------------------------------------------------------------
# Conversation CRUD
# ---------------------------------------------------------------------------

def create_conversation(db: Session, user_id: int, title: str = "New conversation") -> Conversation:
    """Create a new conversation for the given user.

    Parameters
    ----------
    db : Session
        Active database session.
    user_id : int
        ID of the user who owns this conversation.
    title : str
        Initial title for the conversation.

    Returns
    -------
    Conversation
        The newly created conversation object.
    """
    now = datetime.now(timezone.utc)
    conversation = Conversation(
        user_id=user_id,
        title=title,
        created_at=now,
        updated_at=now,
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def get_conversations(db: Session, user_id: int) -> list[Conversation]:
    """Return all conversations for a user, ordered by most recent first.

    Parameters
    ----------
    db : Session
        Active database session.
    user_id : int
        ID of the user.

    Returns
    -------
    list[Conversation]
        All conversations (without eager-loaded messages).
    """
    return (
        db.query(Conversation)
        .filter(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )


def get_conversation(db: Session, conversation_id: int) -> Optional[Conversation]:
    """Return a single conversation by ID, or None if not found.

    Parameters
    ----------
    db : Session
        Active database session.
    conversation_id : int
        ID of the conversation to fetch.

    Returns
    -------
    Conversation | None
        The conversation with eagerly-loaded messages, or None.
    """
    return (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )


def delete_conversation(db: Session, conversation_id: int) -> bool:
    """Delete a conversation and all its messages.

    Parameters
    ----------
    db : Session
        Active database session.
    conversation_id : int
        ID of the conversation to delete.

    Returns
    -------
    bool
        True if a conversation was deleted, False if not found.
    """
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if conversation is None:
        return False
    db.delete(conversation)
    db.commit()
    return True


def update_conversation_title(db: Session, conversation_id: int, title: str) -> Optional[Conversation]:
    """Update the title of a conversation.

    Called after the first AI response to set a meaningful title
    based on the conversation content.

    Parameters
    ----------
    db : Session
        Active database session.
    conversation_id : int
        ID of the conversation.
    title : str
        New title text.

    Returns
    -------
    Conversation | None
        Updated conversation, or None if not found.
    """
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if conversation is None:
        return None
    conversation.title = title
    conversation.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(conversation)
    return conversation


# ---------------------------------------------------------------------------
# Message CRUD
# ---------------------------------------------------------------------------

def create_message(
    db: Session,
    conversation_id: int,
    role: str,
    content: str,
    image: Optional[str] = None,
    file_name: Optional[str] = None,
) -> Message:
    """Create a new message in a conversation.

    Parameters
    ----------
    db : Session
        Active database session.
    conversation_id : int
        ID of the conversation this message belongs to.
    role : str
        ``"user"`` or ``"assistant"``.
    content : str
        The message text.
    image : str | None
        Optional base64 data URI for image attachments.
    file_name : str | None
        Optional original filename for attached images.

    Returns
    -------
    Message
        The newly created message object.
    """
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        image=image,
        file_name=file_name,
        created_at=datetime.now(timezone.utc),
    )
    db.add(message)

    # Touch the conversation's updated_at timestamp
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if conversation:
        conversation.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(message)
    return message


def get_messages(db: Session, conversation_id: int) -> list[Message]:
    """Return all messages in a conversation, ordered by creation time.

    Parameters
    ----------
    db : Session
        Active database session.
    conversation_id : int
        ID of the conversation.

    Returns
    -------
    list[Message]
        The conversation's messages in chronological order.
    """
    return (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .all()
    )