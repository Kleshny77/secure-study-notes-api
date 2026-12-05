"""Pytest configuration and fixtures."""

import os
from secrets import token_urlsafe

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

# Use separate test database
TEST_DB = "test_study_notes.db"


@pytest.fixture(autouse=True)
def configured_signing_key(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", token_urlsafe(48))


@pytest.fixture(scope="function")
def db_session():
    """Create a test database session."""
    # Remove test database if exists
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

    # Create test engine
    test_engine = create_engine(
        f"sqlite:///./{TEST_DB}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=test_engine)

    # Create session - use autocommit=False but ensure visibility
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with test database."""

    def override_get_db():
        # Always return the same session for all requests in a test
        # This ensures all operations in a test use the same session
        # Expire all before yielding to see latest committed data from previous requests
        try:
            db_session.expire_all()
        except Exception:
            pass
        yield db_session

    # Override get_db for all dependencies
    app.dependency_overrides[get_db] = override_get_db

    yield TestClient(app)

    # Cleanup
    app.dependency_overrides.clear()
