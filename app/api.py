"""
api.py — FastAPI application for the Simple AI Agent.

Provides a persistent, database-backed chat API with the following
endpoints:

    POST   /api/chat              — send a message and get an AI response
    GET    /api/health            — health check
    GET    /api/conversations     — list all conversations
    GET    /api/conversations/{id} — get a conversation with messages
    DELETE /api/conversations/{id} — delete a conversation

The server runs via uvicorn on port 8001.

How to extend:
    Add new routes with the ``@app`` decorator. Import your handler
    logic from separate modules (e.g. ``app.classifier``) to keep
    this file focused on HTTP concerns.
"""

import sys
import os
from datetime import datetime, timezone
from typing import Optional

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Load environment variables BEFORE any other imports
# ---------------------------------------------------------------------------
load_dotenv()

# ---------------------------------------------------------------------------
# FastAPI bootstrap
# ---------------------------------------------------------------------------

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import init_db, get_db
from app.models import User  # noqa: F401 — ensure models are registered
from app.schemas import (
    ChatRequest,
    ChatResponse,
    ConversationOut,
    ConversationDetailOut,
    MessageOut,
    DeleteResponse,
    ErrorResponse,
    RegisterRequest,
    LoginRequest,
    AuthResponse,
    SettingsOut,
    SettingsUpdate,
)
from app.crud import (
    get_or_create_default_user,
    create_user,
    get_user_by_username,
    get_user_by_id,
    create_conversation,
    get_conversations,
    get_conversation,
    delete_conversation,
    update_conversation_title,
    create_message,
    get_messages,
)
from app.auth import hash_password, verify_password, create_access_token, decode_token
from app.classifier import handle as generate_ai_response

# ---------------------------------------------------------------------------
# Application setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Simple AI Agent",
    description="A general-purpose AI agent with persistent chat history",
    version="1.0.0",
)

# Allow requests from the Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Startup event — initialise the database
# ---------------------------------------------------------------------------

@app.on_event("startup")
def on_startup() -> None:
    _init_database()


def _init_database() -> None:
    """Create tables and ensure a default user exists."""
    try:
        init_db()
        db = next(get_db())
        try:
            get_or_create_default_user(db)
            print(f"👤  Default user ready")
        finally:
            db.close()
        print("🗄️   Database initialised (ai_agent.db)")
    except Exception as exc:
        print(f"❌  Database init failed: {exc}", file=sys.stderr)
        raise


# ---------------------------------------------------------------------------
# Security: JWT bearer token extraction
# ---------------------------------------------------------------------------

security_scheme = HTTPBearer(auto_error=False)


# ---------------------------------------------------------------------------
# Dependency: return the authenticated user from a JWT
# ---------------------------------------------------------------------------

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: Session = Depends(get_db),
) -> User:
    """FastAPI dependency — validate the JWT and return the authenticated user.

    The client must send an ``Authorization: Bearer <token>`` header
    containing a valid JWT obtained from ``/auth/login`` or ``/auth/register``.

    Raises ``401 Unauthorized`` if the token is missing, expired, or invalid.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated — send an Authorization: Bearer <token> header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_token(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token payload missing 'sub'",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = get_user_by_id(db, int(user_id))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


# ---------------------------------------------------------------------------
# Dependency: return the default user (no auth required)
# ---------------------------------------------------------------------------

def get_default_user(db: Session = Depends(get_db)) -> User:
    """FastAPI dependency — return the single default user.

    Since the frontend does not have an auth flow, all API endpoints
    use this dependency instead of ``get_current_user``. The default
    user is created automatically on startup.
    """
    return get_or_create_default_user(db)


# ---------------------------------------------------------------------------
# Helper: convert ORM objects to the timestamp format the frontend expects
# ---------------------------------------------------------------------------

def _to_ms_timestamp(dt: Optional[datetime]) -> int:
    """Convert a datetime to a Unix timestamp in milliseconds."""
    if dt is None:
        return 0
    return int(dt.timestamp() * 1000)


def _message_to_out(msg) -> MessageOut:
    """Convert a Message ORM object to a MessageOut schema."""
    return MessageOut(
        id=msg.id,
        role=msg.role,
        content=msg.content,
        image=msg.image,
        file_name=msg.file_name,
        timestamp=_to_ms_timestamp(msg.created_at),
    )


def _conversation_to_out(conv, message_count: int = 0) -> ConversationOut:
    """Convert a Conversation ORM object to a ConversationOut schema."""
    return ConversationOut(
        id=conv.id,
        title=conv.title,
        message_count=message_count,
        created_at=_to_ms_timestamp(conv.created_at),
        updated_at=_to_ms_timestamp(conv.updated_at),
    )


def _generate_title(user_message: str, ai_response: str) -> str:
    """Generate a short conversation title from the first exchange."""
    # Try the AI response first — it's usually more descriptive
    title = ai_response.strip()
    if title:
        # Strip markdown syntax
        import re
        title = re.sub(r"[#*`_~\[\]]", "", title)
        title = " ".join(title.split())
        if len(title) > 60:
            title = title[:60] + "…"
        return title

    # Fall back to the first user message
    title = user_message.strip()
    if len(title) > 60:
        title = title[:60] + "…"
    return title if title else "New conversation"


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


# -- Health check -----------------------------------------------------------

@app.get("/api/health", response_model=dict, tags=["System"])
def health_check():
    """Return a simple health-check response.

    The frontend calls this to verify the backend is reachable.
    """
    return {"status": "ok"}


# -- Auth (register / login) ------------------------------------------------

@app.post(
    "/api/auth/register",
    response_model=AuthResponse,
    include_in_schema=False,
)
@app.post(
    "/auth/register",
    response_model=AuthResponse,
    responses={400: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
    tags=["Auth"],
)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new user account.

    The password is hashed with bcrypt before storage. Returns a JWT
    token that can be used in subsequent requests as
    ``Authorization: Bearer <token>``.
    """
    if not request.username.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username is required",
        )
    if not request.password.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is required",
        )
    if len(request.password) < 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 4 characters",
        )

    existing = get_user_by_username(db, request.username.strip())
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already taken",
        )

    username = request.username.strip()
    hashed = hash_password(request.password)
    user = create_user(db, username=username, hashed_password=hashed)
    token = create_access_token(user_id=user.id, username=username)

    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        username=user.username,
    )


@app.post(
    "/api/auth/login",
    response_model=AuthResponse,
    include_in_schema=False,
)
@app.post(
    "/auth/login",
    response_model=AuthResponse,
    responses={401: {"model": ErrorResponse}},
    tags=["Auth"],
)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate an existing user and return a JWT token.

    The password is verified against the stored bcrypt hash. On success
    the response includes a Bearer token for authenticated requests.
    """
    if not request.username.strip() or not request.password.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username and password are required",
        )

    user = get_user_by_username(db, request.username.strip())
    if user is None or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token(user_id=user.id, username=user.username)

    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        username=user.username,
    )


# -- Chat -------------------------------------------------------------------

@app.post(
    "/api/chat",
    response_model=ChatResponse,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    tags=["Chat"],
)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_default_user),
):
    """Send a message and receive an AI response.

    If ``conversation_id`` is provided, the message is appended to that
    conversation. Otherwise, a new conversation is created automatically.

    The user message and the AI response are both saved to the database.
    """
    # --- Validate input ---
    if not request.message.strip() and not request.image:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message or image is required",
        )

    message_text = request.message.strip()
    if not message_text:
        message_text = "[Image attached]"

    # --- Resolve or create conversation ---
    # On serverless hosts without DATABASE_URL the SQLite file is wiped when a
    # new instance starts, so a conversation the browser still shows can be
    # gone. Start a new one instead of failing, and fall back to the history
    # the browser sent.
    conv = None
    if request.conversation_id is not None:
        conv = get_conversation(db, request.conversation_id)
        if conv is not None and conv.user_id != user.id:
            conv = None
    recovered = request.conversation_id is not None and conv is None
    if conv is None:
        conv = create_conversation(db, user_id=user.id, title="New conversation")
    conv_id = conv.id

    # --- Save user message ---
    # Extract filename from image if present
    file_name = None
    if request.image:
        file_name = "attached_image"

    create_message(
        db,
        conversation_id=conv_id,
        role="user",
        content=message_text,
        image=request.image,
        file_name=file_name,
    )

    # --- Generate AI response ---
    try:
        # Build history from the database for this conversation
        previous_messages = get_messages(db, conv_id)
        history = [
            {"role": m.role, "content": m.content}
            for m in previous_messages[:-1]  # exclude the one just saved
        ]
        if recovered and not history:
            history = [
                {"role": m.get("role"), "content": m.get("content")}
                for m in request.messages
                if m.get("role") in ("user", "assistant")
                and isinstance(m.get("content"), str)
            ]

        response_text = generate_ai_response(
            message_text,
            model_id=request.model or "groq-llama",
            messages=history,
            image=request.image,
        )
    except HTTPException:
        raise
    except Exception as exc:
        # If AI generation fails, still save a fallback response
        response_text = f"I'm sorry, I encountered an error: {exc}"
        # Don't raise — the user should still get some response

    # --- Save AI response ---
    create_message(
        db,
        conversation_id=conv_id,
        role="assistant",
        content=response_text,
    )

    # --- Update title (only once, after the first exchange) ---
    msg_count = len(get_messages(db, conv_id))
    if msg_count <= 2:  # first user message + first AI response
        new_title = _generate_title(message_text, response_text)
        update_conversation_title(db, conv_id, new_title)

    return ChatResponse(response=response_text, conversation_id=conv_id)


# -- List conversations -----------------------------------------------------

@app.get(
    "/api/conversations",
    response_model=list[ConversationOut],
    tags=["Conversations"],
)
def list_conversations(
    db: Session = Depends(get_db),
    user: User = Depends(get_default_user),
):
    """Return all conversations for the current user, most recent first.

    Each item includes the message count but not the messages themselves.
    Use ``GET /api/conversations/{id}`` to load messages.
    """
    convs = get_conversations(db, user.id)
    result = []
    for conv in convs:
        msg_count = len(conv.messages) if hasattr(conv, "messages") else 0
        result.append(_conversation_to_out(conv, message_count=msg_count))
    return result


# -- Get conversation detail -------------------------------------------------

@app.get(
    "/api/conversations/{conversation_id}",
    response_model=ConversationDetailOut,
    responses={404: {"model": ErrorResponse}},
    tags=["Conversations"],
)
def get_conversation_detail(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_default_user),
):
    """Return a single conversation with all its messages (owner only)."""
    conv = get_conversation(db, conversation_id)
    if conv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found",
        )
    if conv.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found",
        )
    messages = conv.messages if hasattr(conv, "messages") else get_messages(db, conversation_id)
    return ConversationDetailOut(
        id=conv.id,
        title=conv.title,
        messages=[_message_to_out(m) for m in messages],
        created_at=_to_ms_timestamp(conv.created_at),
        updated_at=_to_ms_timestamp(conv.updated_at),
    )


# -- Delete conversation -----------------------------------------------------

@app.delete(
    "/api/conversations/{conversation_id}",
    response_model=DeleteResponse,
    responses={404: {"model": ErrorResponse}},
    tags=["Conversations"],
)
def delete_conversation_endpoint(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_default_user),
):
    """Delete a conversation and all its messages (owner only).

    Returns ``{"success": true}`` on success, or a 404 error if the
    conversation does not exist or belongs to another user.
    """
    conv = get_conversation(db, conversation_id)
    if conv is None or conv.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found",
        )
    deleted = delete_conversation(db, conversation_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found",
        )
    return DeleteResponse(success=True)


# -- Clear all conversations -------------------------------------------------

@app.delete(
    "/api/conversations",
    response_model=DeleteResponse,
    tags=["Conversations"],
)
def clear_all_conversations(
    db: Session = Depends(get_db),
    user: User = Depends(get_default_user),
):
    """Delete ALL conversations for the current user.

    Use with caution — this operation cannot be undone.
    """
    convs = get_conversations(db, user.id)
    for conv in convs:
        delete_conversation(db, conv.id)
    return DeleteResponse(success=True)


# -- Settings -----------------------------------------------------------------

def _mask_key(key: str) -> str:
    if not key or len(key) < 8:
        return ""
    return f"{key[:7]}...{key[-4:]}"


def _update_env_var(key: str, val: str) -> None:
    os.environ[key] = val
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    lines = []
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except Exception:
            lines = []

    found = False
    new_lines = []
    for line in lines:
        if line.strip().startswith(f"{key}="):
            new_lines.append(f"{key}={val}\n")
            found = True
        else:
            new_lines.append(line)
    if not found:
        new_lines.append(f"{key}={val}\n")

    try:
        with open(env_path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
    except Exception as exc:
        print(f"⚠️  Could not write to .env file: {exc}", file=sys.stderr)


@app.get(
    "/api/settings",
    response_model=SettingsOut,
    tags=["Settings"],
)
def get_settings():
    """Return API key configuration status."""
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()

    groq_valid = bool(groq_key and not groq_key.startswith("your_"))
    anthropic_valid = bool(anthropic_key and not anthropic_key.startswith("your_"))

    return SettingsOut(
        groq_key_configured=groq_valid,
        groq_key_masked=_mask_key(groq_key) if groq_valid else "",
        anthropic_key_configured=anthropic_valid,
        anthropic_key_masked=_mask_key(anthropic_key) if anthropic_valid else "",
    )


@app.post(
    "/api/settings",
    response_model=SettingsOut,
    tags=["Settings"],
)
def update_settings(request: SettingsUpdate):
    """Update API keys in memory and .env, and reset LLM clients."""
    from app.llm import reset_client as reset_groq
    from app.claude import reset_client as reset_claude

    if os.environ.get("VERCEL"):
        # The deployment's files are read-only and each instance has its own
        # memory, so a key saved here would be lost on the next cold start.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "API keys can't be saved from the app on Vercel. Add "
                "GROQ_API_KEY / ANTHROPIC_API_KEY in the Vercel project's "
                "Settings > Environment Variables, then redeploy."
            ),
        )

    if request.groq_api_key is not None:
        key_val = request.groq_api_key.strip()
        _update_env_var("GROQ_API_KEY", key_val)
        reset_groq()

    if request.anthropic_api_key is not None:
        key_val = request.anthropic_api_key.strip()
        _update_env_var("ANTHROPIC_API_KEY", key_val)
        reset_claude()

    return get_settings()



# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Start the FastAPI server via uvicorn.

    Usage::

        python -m app.api

    The server listens on ``http://0.0.0.0:8001``.
    """
    import uvicorn

    print("✨  Starting Simple AI Agent API server...")
    print(f"📡  http://0.0.0.0:8001")
    print(f"📖  Swagger docs: http://localhost:8001/docs")
    print(f"🔧  Press Ctrl+C to stop\n")

    uvicorn.run(
        "app.api:app",
        host="0.0.0.0",
        port=8001,
        reload=False,  # set True for hot-reload during development
    )


if __name__ == "__main__":
    main()

# Serverless platforms such as Vercel may not run startup events, so make
# sure the tables and default user exist as soon as the module is imported.
if os.environ.get("VERCEL"):
    _init_database()
