# syntax=docker/dockerfile:1.7-labs
# Build stage
# Using pinned version for reproducibility
FROM python:3.12-slim AS build
WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt requirements-dev.txt ./
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt -r requirements-dev.txt

# Copy application code and run tests
COPY . .
ENV PYTHONPATH=/app
RUN pytest -q

# Create wheels for production dependencies only
RUN pip wheel --no-cache-dir --wheel-dir=/wheels -r requirements.txt

# Runtime stage
# Using pinned version for reproducibility
FROM python:3.12-slim AS runtime

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Create non-root user
RUN groupadd -r app && useradd -r -g app app

# Install curl for healthcheck (before switching user)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy wheels from build stage and install production dependencies
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels

# Copy application code
COPY --chown=app:app . .

# Create directories that need to be writable (for SQLite DB and uploads)
RUN mkdir -p /app/uploads /app/data && chown -R app:app /app/uploads /app/data

# Switch to non-root user
USER app

# Healthcheck
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

EXPOSE 8000

ENTRYPOINT ["uvicorn"]
CMD ["app.main:app", "--host", "0.0.0.0", "--port", "8000"]
