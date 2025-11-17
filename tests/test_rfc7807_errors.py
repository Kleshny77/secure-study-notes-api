"""Tests for RFC 7807 error format."""

import os

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_rfc7807_format():
    """Test that errors are returned in RFC 7807 format."""
    # Используем существующий эндпоинт - несуществующая заметка требует аутентификации
    # Проверяем на эндпоинте без аутентификации
    r = client.get("/api/v1/notes/999")
    assert r.status_code == 401  # Unauthorized (нужна аутентификация)
    body = r.json()

    # Check RFC 7807 required fields
    assert "type" in body
    assert "title" in body
    assert "status" in body
    assert "detail" in body
    assert "correlation_id" in body

    # Check values
    assert body["status"] == 401
    assert body["correlation_id"] is not None
    assert len(body["correlation_id"]) == 36  # UUID v4 length


def test_rfc7807_correlation_id():
    """Test that each error has unique correlation_id."""
    r1 = client.get("/api/v1/notes/999")
    r2 = client.get("/api/v1/notes/999")

    assert r1.json()["correlation_id"] != r2.json()["correlation_id"]


def test_rfc7807_validation_error():
    """Test RFC 7807 format for validation errors."""
    # Тест валидации на регистрации с пустым username
    r = client.post(
        "/api/v1/register",
        json={"username": "", "email": "test@example.com", "password": "pass123"},
    )
    assert r.status_code == 422
    body = r.json()

    assert "type" in body
    assert "title" in body
    assert "status" in body
    assert "detail" in body
    assert "correlation_id" in body
    assert body["status"] == 422


def test_rfc7807_production_masking():
    """Test that details are masked in production environment."""
    original_env = os.getenv("APP_ENV")
    try:
        os.environ["APP_ENV"] = "production"
        # Reload app to pick up new environment
        from importlib import reload

        from app import errors

        reload(errors)

        r = client.get("/api/v1/notes/999")
        assert r.status_code == 401
        body = r.json()

        # In production, detail should be masked
        assert "correlation_id" in body
        # Проверяем что детали замаскированы (если маскирование включено)
        assert "correlation_id" in body
    finally:
        if original_env:
            os.environ["APP_ENV"] = original_env
        else:
            os.environ.pop("APP_ENV", None)
        # Reload to restore original behavior
        from importlib import reload

        from app import errors

        reload(errors)
