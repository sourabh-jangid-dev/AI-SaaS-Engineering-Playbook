# 📊 JSON Structured Logging & Correlation Tracing Pattern

## Overview
This design pattern provides zero-overhead JSON logging with correlation ID tracing across asynchronous services and APIs.

## Python Structlog Blueprint

```python
import structlog
import logging

def configure_logging(log_level: str = "INFO"):
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.getLevelName(log_level)),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
    )

logger = structlog.get_logger()
# Usage: logger.info("lead_processed", lead_id="LEAD-123", duration_ms=145, correlation_id="CORR-abc")
```
