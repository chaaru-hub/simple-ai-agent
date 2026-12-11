"""
database.py — SQLAlchemy database engine, session factory, and Base.

Uses SQLite (ai_agent.db) with CHECK_SAME_THREAD=False so FastAPI
can use the same engine from any thread during development.

How to extend:
    Add new models to models.py and import them in database.py so
    Base.metadata.create_all() picks them up automatically.
"""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# ---------------------------------------------------------------------------
# Database file — created automatically in the project root
# ---------------------------------------------------------------------------
import os

# Vercel functions can only write to /tmp, so the database lives there in
# production. Data in /tmp is lost when the function goes cold.
# Set DATABASE_URL to a Postgres connection string (for example Supabase's
# pooler URL) to keep data between restarts. Without it, SQLite is used.
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = "postgresql://" + DATABASE_URL[len("postgres://"):]

if not DATABASE_URL:
    if os.environ.get("VERCEL"):
        DATABASE_URL = "sqlite:////tmp/ai_agent.db"
    else:
        DATABASE_URL = "sqlite:///ai_agent.db"

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        echo=False,                     # set to True to see all SQL queries
        connect_args={"check_same_thread": False},  # required for FastAPI
    )
else:
    # Serverless functions open few connections and may be frozen between
    # requests, so check each pooled connection before using it.
    engine = create_engine(
        DATABASE_URL,
        echo=False,
        pool_pre_ping=True,
        pool_size=1,
        max_overflow=2,
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""
    pass


def init_db() -> None:
    """Create all tables if they do not exist.

    Safe to call multiple times — SQLAlchemy's ``create_all`` checks
    for existing tables before creating them.
    """
    # Import models so they are registered on Base.metadata before create_all
    from app.models import User, Conversation, Message  # noqa: F401

    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency — yields a session and closes it on teardown."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()