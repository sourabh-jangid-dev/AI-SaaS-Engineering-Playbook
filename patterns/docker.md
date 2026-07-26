# 🐳 Docker Container Security & Optimization Pattern

## Overview
This design pattern standardizes Dockerfile construction, multi-stage builds, non-root user execution, health checks, and Docker Compose orchestration.

```
[Development Build] ──> [Multi-stage Dockerfile] ──> [Non-Root User] ──> [Health Check Gate]
                                                                                │
[Secrets Management via .env] ◄─────────────────────────────────────────────────┘
```

## Production Guidelines

1. **Never Run as Root:** Explicitly add a non-root user (`USER appuser`) in all Dockerfiles.
2. **Pinned Image Tags:** Never use `:latest`. Always specify precise version tags (e.g., `python:3.11-slim`, `redis:7-alpine`).
3. **Health Checks:** Every service in `docker-compose.yml` MUST declare a health check script and interval.

## Hardened Multi-Stage Dockerfile

```dockerfile
# Build Stage
FROM python:3.11-slim AS builder

WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir --prefix=/install .

# Production Stage
FROM python:3.11-slim AS runner

WORKDIR /app

# Security: Non-root user
RUN adduser --disabled-password --gecos '' appuser

COPY --from=builder /install /usr/local
COPY src/ src/

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
