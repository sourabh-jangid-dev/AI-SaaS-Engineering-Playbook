# ⚡ Production FastAPI Service Pattern

## Overview
This design pattern standardizes asynchronous request handling, Pydantic validation, dependency injection, global exception handling, and rate limiting in FastAPI.

```
[Inbound HTTP] ──> [Rate Limiter] ──> [Correlation ID Middleware]
                                                  │
[Pydantic Validation] <── [Route Handler] <───────┘
         │
         ├──> [Service Layer] ──> [Async DB / LLM Client]
         │
[Response Model Envelope] ──> [Client]
```

## Production Guidelines

1. **Async Endpoints:** Declare all I/O-bound route handlers as `async def`.
2. **Pydantic Response Envelopes:** Enforce consistent JSON responses `{ "data": ..., "meta": ... }`.
3. **Global Exception Handling:** Never leak stack trace details to API clients in production (`APP_ENV=production`).

## Code Blueprint

```python
from fastapi import FastAPI, Request, HTTPException, Depends, status
from fastapi.responses import JSONResponse
import uuid
import structlog

logger = structlog.get_logger()
app = FastAPI(title="AI SaaS API")

@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID", f"CORR-{uuid.uuid4().hex[:8]}")
    request.state.correlation_id = correlation_id
    
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    return response

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    correlation_id = getattr(request.state, "correlation_id", "UNKNOWN")
    logger.error("unhandled_exception", error=str(exc), correlation_id=correlation_id)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": "An unexpected error occurred."},
            "meta": {"correlation_id": correlation_id}
        }
    )
```
