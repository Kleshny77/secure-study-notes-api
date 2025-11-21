"""Database configuration and session management."""

import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Ensure data directory exists (only in container environment)
# Check if we're in a container by checking if /app exists or DATABASE_URL is set
_db_path = os.getenv("DATABASE_URL", "sqlite:////app/data/study_notes.db")
if _db_path.startswith("sqlite:////app/"):
    # We're likely in a container, try to create /app/data
    try:
        DATA_DIR = Path("/app/data")
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    except (PermissionError, OSError):
        # If /app doesn't exist or we don't have permissions, skip
        # This happens during tests outside container
        pass

# SQLite database
SQLALCHEMY_DATABASE_URL = _db_path

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency for getting database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)
