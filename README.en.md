# Study Notes API

[Русский](README.md) · **English**

![CI](https://github.com/Kleshny77/secure-study-notes-api/actions/workflows/ci-minimal.yml/badge.svg)

A FastAPI service for personal study notes with user accounts, tags, and image uploads. It brings together the practical assignments for the Secure Software Development course, including the API, tests, security requirements, and architectural decisions.

[Threat model](docs/threat-model/) · [Security requirements](docs/security-nfr/) · [Architecture decisions](docs/adr/)

## Contents

- [Requirements](#requirements)
- [Install and run](#install-and-run)
- [Configuration](#configuration)
- [API](#api)
- [Tests](#tests)
- [Architecture](#architecture)
- [Security](#security)
- [License](#license)

## Requirements

- Python 3.10 or later
- Git
- make (optional)

## Install and run

### 1. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies
pre-commit install
```

### 3. Start the application

Set your own JWT signing key before startup. Store it in the secret store for this environment and reuse it across restarts.

```bash
export SECRET_KEY="$(openssl rand -hex 32)"
export DATABASE_URL="sqlite:///./study_notes.db"
uvicorn app.main:app --reload
```

For Docker Compose, supply that key through the environment or a local `.env` file. The default published port binds to the local machine.

The service is available at `http://localhost:8000`. Open the Swagger API documentation at `http://localhost:8000/docs`.

## Configuration

### Environment variables

- `SECRET_KEY` is a required JWT signing key of at least 32 bytes. Startup rejects an empty or short value and the former example key.
- `UPLOAD_DIR` sets the upload directory. The default is `./uploads`.

### Database

The service uses SQLite and creates `study_notes.db` on first launch by default.

Store credentials in environment variables or GitHub Secrets.

## API

The base path is `/api/v1`.

### Authentication

#### Register a user

```http
POST /api/v1/register
Content-Type: application/json

{
  "username": "user123",
  "email": "user@example.com",
  "password": "YOUR_TEST_PASSWORD"
}
```

#### Sign in

```http
POST /api/v1/login
Content-Type: application/x-www-form-urlencoded

username=user123&password=YOUR_TEST_PASSWORD
```

Example response:

```json
{
  "access_token": "<token>",
  "token_type": "bearer"
}
```

#### Get the current user

```http
GET /api/v1/me
Authorization: Bearer <token>
```

### Notes

All note operations require authentication.

#### Create a note

```http
POST /api/v1/notes
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "My note",
  "body": "Note contents",
  "tag_names": ["python", "fastapi"]
}
```

#### List notes

```http
GET /api/v1/notes
Authorization: Bearer <token>
```

#### List notes by tag

```http
GET /api/v1/notes?tag=python
Authorization: Bearer <token>
```

#### Get a note by ID

```http
GET /api/v1/notes/{note_id}
Authorization: Bearer <token>
```

#### Update a note

```http
PUT /api/v1/notes/{note_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Updated title",
  "body": "Updated contents",
  "tag_names": ["updated"]
}
```

#### Delete a note

```http
DELETE /api/v1/notes/{note_id}
Authorization: Bearer <token>
```

### Tags

#### Create a tag

```http
POST /api/v1/tags
Content-Type: application/json

{
  "name": "python"
}
```

#### List tags

```http
GET /api/v1/tags
```

#### Get a tag by ID

```http
GET /api/v1/tags/{tag_id}
```

#### Update a tag

```http
PUT /api/v1/tags/{tag_id}
Content-Type: application/json

{
  "name": "updated_tag"
}
```

#### Delete a tag

```http
DELETE /api/v1/tags/{tag_id}
```

### File uploads

#### Upload an image

```http
POST /upload
Content-Type: multipart/form-data

file: <binary>
```

The service accepts PNG, JPEG, and GIF and identifies the format from the file signature.

### Error format

Error responses follow RFC 7807.

```json
{
  "type": "https://api.example.com/problems/http_error",
  "title": "HTTP Error",
  "status": 404,
  "detail": "Not found",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

## Tests

### Run the full suite

```bash
pytest -q
```

### Run with verbose output

```bash
pytest -v
```

### Run one test

```bash
pytest tests/test_mvp.py::test_create_note -v
```

### Run formatting and quality checks

```bash
ruff check --fix .
black .
isort .
pytest -q
pre-commit run --all-files
```

## Architecture

### Project structure

```text
.
├── app/
│   ├── main.py          # Application entry point, registration, and sign-in
│   ├── routers.py       # Note and tag endpoints
│   ├── models.py        # SQLAlchemy models
│   ├── schemas.py       # Pydantic schemas
│   ├── crud.py          # CRUD operations
│   ├── auth.py          # Authentication and authorization
│   ├── database.py      # Database configuration
│   ├── security.py      # Security utilities
│   ├── errors.py        # RFC 7807 error handling
│   └── upload.py        # File uploads
├── tests/
│   ├── test_mvp.py      # Tests for core functionality
│   ├── conftest.py      # pytest configuration
│   └── ...              # Additional tests
├── docs/
│   └── adr/             # Architecture decision records
└── requirements.txt    # Dependencies
```

### Main components

- **FastAPI** for HTTP endpoints.
- **SQLAlchemy** for database access.
- **Pydantic** for data validation.
- **JWT** for token-based authentication.
- **bcrypt** for password hashing.

## Security

### Implemented controls

1. **Authentication**
   - JWT authentication
   - bcrypt password hashing
   - Rate limit of five attempts in five minutes to slow password guessing

2. **Authorization**
   - Users can access their own notes
   - Permission checks on protected note operations

3. **Validation and sanitization**
   - Pydantic validation of inputs
   - Sanitization of user input
   - Size limits of 200 characters for a title and 10,000 for a note body

4. **SQL injection defenses**
   - Parameterized queries through the SQLAlchemy ORM

5. **File uploads**
   - File signature checking
   - Path traversal and symbolic link checks
   - UUID-based filenames

6. **Secret management**
   - Environmental configuration for secrets
   - Log redaction
   - Required JWT signing key validation at startup

7. **Error handling**
   - RFC 7807 error responses
   - Timing defenses during authentication
   - Correlation IDs for troubleshooting

8. **CORS**
   - Configured CORS middleware

### Production deployment

- Set a unique `SECRET_KEY` in the environment.
- Use PostgreSQL as the production database.
- Configure HTTPS.
- Put a reverse proxy such as nginx in front of the service.
- Configure monitoring and logging.
- Keep dependencies current.

## Architecture decision records

The decision records are in `docs/adr/`.

- **ADR-001** defines RFC 7807 error responses.
- **ADR-002** covers file upload validation.
- **ADR-003** covers environment-based secret management.

## Development

### Branches and pull requests

- Use `dev` and focused branches such as `p02-<short-topic>`.
- Open pull requests against `main` using the template.
- CI must pass before merging.

### Before opening a pull request

```bash
ruff check --fix .
black .
isort .
pytest -q
pre-commit run --all-files
```

## CI/CD

The GitHub Actions **CI** workflow is required for `main`.

## License

MIT
