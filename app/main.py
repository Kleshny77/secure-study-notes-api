import os

from fastapi import FastAPI, File, HTTPException, Request, UploadFile

from app.errors import problem
from app.upload import secure_save

app = FastAPI(title="SecDev Course App", version="0.1.0")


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


@app.get("/health")
def health():
    return {"status": "ok"}


# Example minimal entity (for tests/demo)
_DB = {"items": []}


@app.post("/items")
def create_item(name: str):
    if not name or len(name) > 100:
        raise ApiError(
            code="validation_error", message="name must be 1..100 chars", status=422
        )
    item = {"id": len(_DB["items"]) + 1, "name": name}
    _DB["items"].append(item)
    return item


@app.get("/items/{item_id}")
def get_item(item_id: int):
    for it in _DB["items"]:
        if it["id"] == item_id:
            return it
    raise ApiError(code="not_found", message="item not found", status=404)


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload image file with security validation."""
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
