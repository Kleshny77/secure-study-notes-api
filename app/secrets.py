"""Secrets management with environment variables and log masking."""

import os
import re
from typing import Dict, Optional


def get_secret(key: str, default: Optional[str] = None, required: bool = False) -> str:
    """
    Get secret from environment variable.

    Args:
        key: Environment variable name
        default: Default value if not found
        required: If True, raise error if secret is not found

    Returns:
        Secret value as string

    Raises:
        ValueError: If required secret is not found
    """
    value = os.getenv(key, default)
    if required and value is None:
        raise ValueError(f"Required secret '{key}' is not set")
    return value or ""


def mask_secrets(data: str) -> str:
    """
    Mask secrets in log messages.

    Args:
        data: Log message string

    Returns:
        Masked log message
    """
    # Patterns to match secret-like values
    secret_patterns = [
        r"(?i)(password|passwd|pwd)\s*[:=]\s*['\"]?([^'\",\s]+)['\"]?",
        r"(?i)(secret|api_key|apikey|token|auth)\s*[:=]\s*['\"]?([^'\",\s]+)['\"]?",
        r"(?i)(key|credential)\s*[:=]\s*['\"]?([^'\",\s]+)['\"]?",
    ]

    masked = data
    for pattern in secret_patterns:
        masked = re.sub(pattern, r"\1: ***MASKED***", masked)

    # Mask environment variables that look like secrets
    env_secret_keys = [
        "SECRET",
        "PASSWORD",
        "KEY",
        "TOKEN",
        "API_KEY",
        "CREDENTIAL",
    ]
    for env_key in env_secret_keys:
        env_value = os.getenv(env_key)
        if env_value:
            masked = masked.replace(env_value, "***MASKED***")

    return masked


def validate_required_secrets(required_keys: list[str]) -> Dict[str, str]:
    """
    Validate that all required secrets are present.

    Args:
        required_keys: List of required secret keys

    Returns:
        Dictionary of secret keys and values

    Raises:
        ValueError: If any required secret is missing
    """
    secrets = {}
    missing = []
    for key in required_keys:
        value = os.getenv(key)
        if value:
            secrets[key] = value
        else:
            missing.append(key)

    if missing:
        raise ValueError(
            f"Missing required secrets: {', '.join(missing)}. "
            "Please set them as environment variables."
        )

    return secrets
