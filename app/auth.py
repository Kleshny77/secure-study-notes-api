"""Authentication and authorization utilities."""

import os
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from typing import Optional

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User

# Fingerprint of the former example key, which must be replaced on existing deployments.
_LEGACY_KEY_DIGEST = "0d356ede0ba49981912e357d2b5ef4a870a721fd186a5b0881e7425f08b68e13"


def get_signing_key() -> str:
    """Load the configured JWT signing key without exposing it in errors."""
    key = os.environ.get("SECRET_KEY", "")
    key_bytes = key.encode()
    if (
        len(key_bytes) < 32
        or not key.strip()
        or sha256(key_bytes).hexdigest() == _LEGACY_KEY_DIGEST
    ):
        raise RuntimeError(
            "SECRET_KEY must be an independently generated key of at least 32 bytes"
        )
    return key


ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

security = HTTPBearer(auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )
    except Exception:
        return False


def get_password_hash(password: str) -> str:
    """Hash a password."""
    # Truncate password to 72 bytes if needed (bcrypt limit)
    password_bytes = password.encode("utf-8")
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode("utf-8")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, get_signing_key(), algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """Get current authenticated user from JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise credentials_exception
    try:
        token = credentials.credentials
        payload = jwt.decode(
            token,
            get_signing_key(),
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
        user_id_str = payload.get("sub")
        if user_id_str is None:
            raise credentials_exception
        # Convert string to int (JWT sub must be string)
        user_id: int = int(user_id_str)
    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_exception
    # Refresh session to see latest data from previous requests
    # This is critical for tests where user is created in previous request
    try:
        db.expire_all()
    except Exception:
        pass  # Ignore if session is in invalid state
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user


def get_current_user_id(current_user: User = Depends(get_current_user)) -> int:
    """Get current user ID."""
    return current_user.id
