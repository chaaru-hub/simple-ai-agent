"""Vercel serverless entry point: serves the FastAPI app under /api/*."""

from app.api import app  # noqa: F401
