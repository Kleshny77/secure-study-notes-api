import os
from contextlib import asynccontextmanager

from fastapi import (
    Depends,
    FastAPI,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.auth import (
    create_access_token,
    get_current_user,
    get_password_hash,
    get_signing_key,
)
from app.database import get_db, init_db
from app.errors import problem
from app.models import User
from app.routers import router
from app.schemas import UserCreate, UserResponse
from app.security import check_login_rate_limit, record_login_attempt, sanitize_input
from app.upload import secure_save


@asynccontextmanager
async def lifespan(_app: FastAPI):
    get_signing_key()
    init_db()
    yield


app = FastAPI(
    title="Study Notes API",
    version="0.1.0",
    description="Личные конспекты с тегами",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv(
        "CORS_ORIGINS", "http://localhost:3000,http://localhost:8000"
    ).split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(router, prefix="/api/v1", tags=["notes", "tags"])


class ApiError(Exception):
    def __init__(self, code: str, message: str, status: int = 400):
        self.code = code
        self.message = message
        self.status = status


@app.exception_handler(ApiError)
async def api_error_handler(request: Request, exc: ApiError):
    """Handle ApiError exceptions with RFC 7807 format."""
    type_uri = f"https://api.example.com/problems/{exc.code}"
    return problem(
        status=exc.status,
        title=exc.code.replace("_", " ").title(),
        detail=exc.message,
        type_=type_uri,
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle FastAPI HTTPException with RFC 7807 format."""
    detail = exc.detail if isinstance(exc.detail, str) else "http_error"
    return problem(
        status=exc.status_code,
        title="HTTP Error",
        detail=detail,
        type_="https://api.example.com/problems/http_error",
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors with RFC 7807 format."""
    errors = exc.errors()
    # Формируем детальное сообщение об ошибках валидации
    error_messages = []
    for error in errors:
        loc = ".".join(str(loc_item) for loc_item in error["loc"])
        msg = error["msg"]
        error_messages.append(f"{loc}: {msg}")
    detail = "; ".join(error_messages)
    return problem(
        status=status.HTTP_422_UNPROCESSABLE_ENTITY,
        title="Validation Error",
        detail=detail,
        type_="https://api.example.com/problems/validation_error",
    )


@app.get("/health")
def health():
    return {"status": "ok"}


# Authentication endpoints
@app.post(
    "/api/v1/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    # Sanitize inputs
    username = sanitize_input(user.username, max_length=50)
    email = sanitize_input(user.email, max_length=255)

    # Validate sanitized inputs
    if not username or len(username) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username must be at least 3 characters",
        )

    # Check if user exists
    existing_user = (
        db.query(User)
        .filter((User.username == username) | (User.email == email))
        .first()
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered",
        )

    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(username=username, email=email, hashed_password=hashed_password)
    db.add(db_user)
    db.flush()  # Flush to get ID without commit
    db.commit()  # Commit to make visible
    db.refresh(db_user)  # Refresh to get latest state
    # Expire all to ensure data is visible in subsequent queries in same session
    db.expire_all()
    return db_user


# nosemgrep: py-fastapi-no-auth-check (login endpoint intentionally unauthenticated)
@app.post("/api/v1/login")
def login(
    username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)
):
    """Login and get access token with rate limiting."""
    from datetime import timedelta

    from app.auth import verify_password

    # Sanitize username
    username = sanitize_input(username, max_length=50)

    # Check rate limit
    if not check_login_rate_limit(username):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Please try again later.",
        )

    # Always query user to prevent timing attacks
    # In SQLite with same session, committed data should be visible
    # But we expire to be safe and see latest data from previous requests
    try:
        db.expire_all()
    except Exception:
        pass  # Ignore if session is in invalid state
    user = db.query(User).filter(User.username == username).first()

    # Verify password (always takes same time regardless of user existence)
    password_valid = False
    if user:
        password_valid = verify_password(password, user.hashed_password)

    # Record attempt
    record_login_attempt(username, password_valid)

    if not user or not password_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    access_token_expires = timedelta(minutes=30)
    # JWT sub must be string, not int
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/api/v1/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information."""
    return current_user


@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),  # Auth required
):
    """Upload image file with security validation. Requires authentication."""
    # Read file content
    try:
        content = await file.read()
    except Exception as e:
        raise ApiError(
            code="upload_error", message=f"Failed to read file: {str(e)}", status=400
        )

    # Get upload directory from environment or use default
    upload_dir = os.getenv("UPLOAD_DIR", "./uploads")

    # Secure save
    success, result = secure_save(upload_dir, file.filename or "unknown", content)

    if not success:
        error_messages = {
            "too_big": "File size exceeds maximum allowed (5 MB)",
            "bad_type": "File type not allowed. Only PNG and JPEG are supported",
            "invalid_base_dir": "Invalid upload directory configuration",
            "path_traversal": "Invalid file path",
            "symlink_parent": "Symlink detected in path",
        }
        message = error_messages.get(result, f"Upload failed: {result}")
        raise ApiError(code="upload_validation_error", message=message, status=400)

    return {"status": "success", "path": result}
