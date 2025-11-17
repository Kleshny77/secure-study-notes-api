"""Security utilities and middleware."""

import time
from collections import defaultdict
from typing import Dict

from fastapi import HTTPException, Request, status
from starlette.middleware.base import BaseHTTPMiddleware

# Rate limiting storage (in-memory, use Redis in production)
_rate_limit_store: Dict[str, list] = defaultdict(list)

# Rate limit configuration
MAX_LOGIN_ATTEMPTS = 5
LOGIN_WINDOW_SECONDS = 300  # 5 minutes
MAX_REQUESTS_PER_MINUTE = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting."""

    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"

        # Check rate limit
        current_time = time.time()
        key = f"{client_ip}:{request.url.path}"

        # Clean old entries
        _rate_limit_store[key] = [
            t for t in _rate_limit_store[key] if current_time - t < 60  # Last minute
        ]

        # Check limit
        if len(_rate_limit_store[key]) >= MAX_REQUESTS_PER_MINUTE:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again later.",
            )

        # Add current request
        _rate_limit_store[key].append(current_time)

        response = await call_next(request)
        return response


def check_login_rate_limit(username: str) -> bool:
    """
    Check if login attempts exceed rate limit.

    Returns:
        True if allowed, False if rate limited
    """
    current_time = time.time()
    key = f"login:{username}"

    # Clean old attempts
    _rate_limit_store[key] = [
        t for t in _rate_limit_store[key] if current_time - t < LOGIN_WINDOW_SECONDS
    ]

    # Check limit
    if len(_rate_limit_store[key]) >= MAX_LOGIN_ATTEMPTS:
        return False

    return True


def record_login_attempt(username: str, success: bool):
    """Record a login attempt."""
    key = f"login:{username}"
    if not success:
        _rate_limit_store[key].append(time.time())


def sanitize_input(text: str, max_length: int = 10000) -> str:
    """
    Sanitize user input to prevent injection attacks.

    Args:
        text: Input text to sanitize
        max_length: Maximum allowed length

    Returns:
        Sanitized text
    """
    if not text:
        return ""

    # Remove null bytes
    text = text.replace("\x00", "")

    # Truncate to max length
    if len(text) > max_length:
        text = text[:max_length]

    # Remove control characters except newlines and tabs
    sanitized = ""
    for char in text:
        if ord(char) >= 32 or char in "\n\t":
            sanitized += char

    return sanitized
