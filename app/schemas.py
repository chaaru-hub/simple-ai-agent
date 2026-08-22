"""
schemas.py — Pydantic models for request/response serialisation.

These schemas define the shape of all API request bodies and JSON
responses, providing automatic validation and documentation.

How to extend:
    When adding new API endpoints, define matching request/response
    schemas here. Use ``Field(description=...)`` to document fields.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    """Body for POST /api/chat."""
    message: str = Field(..., description="The user's current message text")
    messages: list[dict] = Field(default_factory=list, description="Conversation history sent from the frontend")
    image: Optional[str] = Field(None, description="Base64 data URI of an attached image")
    model: Optional[str] = Field(None, description="Model identifier (e.g. 'llama-3.3-70b')")
    conversation_id: Optional[int] = Field(None, description="Existing conversation ID, or null to create a new one")


class ChatResponse(BaseModel):
    """Response body for POST /api/chat."""
    response: str = Field(..., description="The AI-generated response text")
    conversation_id: int = Field(..., description="The conversation this message belongs to")


# ---------------------------------------------------------------------------
# Message
# ---------------------------------------------------------------------------

class MessageOut(BaseModel):
    """A single message returned to the frontend."""
    id: int = Field(..., description="Message ID")
    role: str = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., description="Message text content")
    image: Optional[str] = Field(None, description="Base64 data URI (user messages only)")
    file_name: Optional[str] = Field(None, description="Original filename of attached image")
    timestamp: int = Field(..., description="Unix timestamp in milliseconds")

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Conversation
# ---------------------------------------------------------------------------

class ConversationOut(BaseModel):
    """A conversation summary returned in the sidebar list."""
    id: int = Field(..., description="Conversation ID")
    title: str = Field(..., description="Auto-generated title")
    message_count: int = Field(0, description="Number of messages in this conversation")
    created_at: int = Field(..., description="Unix timestamp in milliseconds")
    updated_at: int = Field(..., description="Unix timestamp in milliseconds")

    class Config:
        from_attributes = True


class ConversationDetailOut(BaseModel):
    """Full conversation detail including all messages."""
    id: int = Field(..., description="Conversation ID")
    title: str = Field(..., description="Auto-generated title")
    messages: list[MessageOut] = Field(default_factory=list, description="All messages in the conversation")
    created_at: int = Field(..., description="Unix timestamp in milliseconds")
    updated_at: int = Field(..., description="Unix timestamp in milliseconds")

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Generic
# ---------------------------------------------------------------------------

class DeleteResponse(BaseModel):
    """Response body for DELETE operations."""
    success: bool = Field(..., description="True if the deletion was successful")


class ErrorResponse(BaseModel):
    """Standard error response body."""
    error: str = Field(..., description="Human-readable error message")
    detail: Optional[str] = Field(None, description="Additional error details (optional)")


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

class RegisterRequest(BaseModel):
    """Body for POST /auth/register."""
    username: str = Field(..., min_length=3, max_length=100, description="Desired username")
    password: str = Field(..., min_length=6, description="Password (min 6 characters)")
    email: Optional[str] = Field(None, description="Optional email address")


class LoginRequest(BaseModel):
    """Body for POST /auth/login."""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")


class AuthResponse(BaseModel):
    """Response body for successful auth operations."""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field("bearer", description="Token type (always 'bearer')")
    user_id: int = Field(..., description="The authenticated user's ID")
    username: str = Field(..., description="The authenticated user's username")


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

class SettingsOut(BaseModel):
    """Response body for GET /api/settings."""
    groq_key_configured: bool = Field(..., description="Whether a Groq API key is set")
    groq_key_masked: str = Field(..., description="Masked Groq API key string")
    anthropic_key_configured: bool = Field(..., description="Whether an Anthropic API key is set")
    anthropic_key_masked: str = Field(..., description="Masked Anthropic API key string")


class SettingsUpdate(BaseModel):
    """Body for POST /api/settings."""
    groq_api_key: Optional[str] = Field(None, description="Groq API key to set or clear")
    anthropic_api_key: Optional[str] = Field(None, description="Anthropic API key to set or clear")