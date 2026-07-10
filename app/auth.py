"""
auth.py — JWT authentication utilities.

Provides password hashing/verification with bcrypt and JWT token
creation/validation for the FastAPI backend.

How to extend:
    Change JWT_EXPIRATION_MINUTES to alter token lifetime.
    Add refresh-token logic by creating a second token type with
    a longer expiration and a /auth/refresh endpoint.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Configuration — override via .env
# ---------------------------------------------------------------------------

SECRET_KEY: str = os.getenv(
    "JWT_SECRET_KEY",
    "change-me-to-a-random-secret-in-production-abc123",
)
ALGORITHM: str = "HS256"
JWT_EXPIRATION_MINUTES: int = int(os.getenv("JWT_EXPIRATION_MINUTES", "1440"))  # 24h


# ---------------------------------------------------------------------------
# Password hashing
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """Hash a plaintext password with bcrypt (salting is automatic).

    Parameters
    ----------
    password : str
        The plaintext password to hash.

    Returns
    -------
    str
        The bcrypt hash as a UTF-8 string (includes the salt).
    """
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plaintext: str, hashed: str) -> bool:
    """Verify a plaintext password against a bcrypt hash.

    Parameters
    ----------
    plaintext : str
        The plaintext password to check.
    hashed : str
        The stored bcrypt hash.

    Returns
    -------
    bool
        True if the password matches, False otherwise.
    """
    try:
        return bcrypt.checkpw(plaintext.encode("utf-8"), hashed.encode("utf-8"))
    except (ValueError, AttributeError):
        return False


# ---------------------------------------------------------------------------
# JWT tokens
# ---------------------------------------------------------------------------

def create_access_token(user_id: int, username: str) -> str:
    """Create a signed JWT access token.

    The token encodes the user ID, username, and an expiration timestamp
    so the backend can authenticate requests without querying the database
    on every call.

    Parameters
    ----------
    user_id : int
        The user's database ID.
    username : str
        The user's username (included for convenience in frontend).

    Returns
    -------
    str
        The encoded JWT string.
    """
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "username": username,
        "iat": now,
        "exp": now + timedelta(minutes=JWT_EXPIRATION_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    """Verify and decode a JWT token.

    Parameters
    ----------
    token : str
        The JWT string (without 'Bearer ' prefix).

    Returns
    -------
    dict | None
        The decoded payload if valid, or None if expired/invalid.
    """
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None