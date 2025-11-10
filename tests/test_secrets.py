"""Tests for secrets management."""

import os
from unittest.mock import patch

import pytest

from app.secrets import get_secret, mask_secrets, validate_required_secrets


def test_get_secret_exists():
    """Test getting secret that exists."""
    with patch.dict(os.environ, {"TEST_SECRET": "test_value"}):
        value = get_secret("TEST_SECRET")
        assert value == "test_value"


def test_get_secret_not_exists():
    """Test getting secret that doesn't exist."""
    with patch.dict(os.environ, {}, clear=True):
        value = get_secret("NONEXISTENT_SECRET")
        assert value == ""


def test_get_secret_with_default():
    """Test getting secret with default value."""
    with patch.dict(os.environ, {}, clear=True):
        value = get_secret("NONEXISTENT_SECRET", default="default_value")
        assert value == "default_value"


def test_get_secret_required_exists():
    """Test getting required secret that exists."""
    with patch.dict(os.environ, {"REQUIRED_SECRET": "required_value"}):
        value = get_secret("REQUIRED_SECRET", required=True)
        assert value == "required_value"


def test_get_secret_required_not_exists():
    """Test getting required secret that doesn't exist raises error."""
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="Required secret"):
            get_secret("REQUIRED_SECRET", required=True)


def test_mask_secrets_password():
    """Test masking passwords in log messages."""
    log_message = 'password: "secret123"'
    masked = mask_secrets(log_message)
    assert "password" in masked
    assert "secret123" not in masked
    assert "***MASKED***" in masked


def test_mask_secrets_api_key():
    """Test masking API keys in log messages."""
    log_message = 'api_key: "sk-1234567890"'
    masked = mask_secrets(log_message)
    assert "api_key" in masked
    assert "sk-1234567890" not in masked
    assert "***MASKED***" in masked


def test_mask_secrets_token():
    """Test masking tokens in log messages."""
    log_message = 'token: "bearer_token_here"'
    masked = mask_secrets(log_message)
    assert "token" in masked
    assert "bearer_token_here" not in masked
    assert "***MASKED***" in masked


def test_mask_secrets_multiple():
    """Test masking multiple secrets in one message."""
    log_message = 'password: "pass123", api_key: "key456", token: "token789"'
    masked = mask_secrets(log_message)
    assert "pass123" not in masked
    assert "key456" not in masked
    assert "token789" not in masked
    assert masked.count("***MASKED***") >= 3


def test_mask_secrets_env_variables():
    """Test masking secrets from environment variables."""
    with patch.dict(os.environ, {"SECRET_KEY": "my_secret_key"}):
        log_message = "Using secret: my_secret_key"
        masked = mask_secrets(log_message)
        assert "my_secret_key" not in masked
        assert "***MASKED***" in masked


def test_validate_required_secrets_all_present():
    """Test validation when all required secrets are present."""
    with patch.dict(
        os.environ, {"SECRET1": "value1", "SECRET2": "value2", "SECRET3": "value3"}
    ):
        secrets = validate_required_secrets(["SECRET1", "SECRET2", "SECRET3"])
        assert secrets["SECRET1"] == "value1"
        assert secrets["SECRET2"] == "value2"
        assert secrets["SECRET3"] == "value3"


def test_validate_required_secrets_missing():
    """Test validation when required secrets are missing."""
    with patch.dict(os.environ, {"SECRET1": "value1"}, clear=True):
        with pytest.raises(ValueError, match="Missing required secrets"):
            validate_required_secrets(["SECRET1", "SECRET2", "SECRET3"])


def test_validate_required_secrets_partial():
    """Test validation when some required secrets are missing."""
    with patch.dict(os.environ, {"SECRET1": "value1"}, clear=True):
        with pytest.raises(ValueError, match="Missing required secrets"):
            validate_required_secrets(["SECRET1", "SECRET2"])
