"""RFC 7807 Problem Details for HTTP APIs error handler."""

import os
from typing import Any, Dict
from uuid import uuid4

from fastapi.responses import JSONResponse


def problem(
    status: int,
    title: str,
    detail: str,
    type_: str = "about:blank",
    extras: Dict[str, Any] | None = None,
) -> JSONResponse:
    """
    Create RFC 7807 Problem Details response.

    Args:
        status: HTTP status code
        title: Short, human-readable summary of the problem type
        detail: Human-readable explanation specific to this occurrence
        type_: URI reference that identifies the problem type (default: "about:blank")
        extras: Additional fields to include in the response

    Returns:
        JSONResponse with RFC 7807 format
    """
    cid = str(uuid4())
    payload: Dict[str, Any] = {
        "type": type_,
        "title": title,
        "status": status,
        "detail": detail,
        "correlation_id": cid,
    }

    # Mask details in production environment
    app_env = os.getenv("APP_ENV", "development")
    if app_env == "production" and detail:
        # Mask sensitive details but keep correlation_id
        payload["detail"] = "An error occurred. Use correlation_id for support."

    if extras:
        payload.update(extras)

    return JSONResponse(payload, status_code=status)
