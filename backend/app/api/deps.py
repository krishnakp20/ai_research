"""Shared FastAPI dependencies, re-exported so endpoint modules import
from one place instead of reaching into `app.db` directly."""

from app.db.session import get_db

__all__ = ["get_db"]
