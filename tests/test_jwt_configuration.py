"""Regression coverage for JWT startup configuration."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.mark.parametrize("configured_key", [None, "", "short-test-value"])
def test_startup_rejects_missing_or_short_signing_key(monkeypatch, configured_key):
    if configured_key is None:
        monkeypatch.delenv("SECRET_KEY", raising=False)
    else:
        monkeypatch.setenv("SECRET_KEY", configured_key)

    with pytest.raises(RuntimeError, match="SECRET_KEY"), TestClient(app):
        pytest.fail("The server unexpectedly accepted an invalid signing key")
