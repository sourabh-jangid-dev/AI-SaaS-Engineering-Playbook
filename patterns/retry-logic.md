# 🔁 Exponential Backoff & Circuit Breaker Pattern

## Overview
This design pattern protects upstream AI endpoints and external APIs from cascade failures by implementing exponential backoff with full jitter and circuit breakers.

## Python Retry Blueprint

```python
import asyncio
import random
import structlog

logger = structlog.get_logger()

async def retry_with_backoff(coro_fn, max_retries: int = 3, base_delay: float = 1.0, max_delay: float = 30.0):
    for attempt in range(1, max_retries + 1):
        try:
            return await coro_fn()
        except Exception as exc:
            if attempt == max_retries:
                logger.error("retries_exhausted", attempt=attempt, error=str(exc))
                raise exc
            
            # Exponential backoff with full jitter
            sleep_time = min(max_delay, base_delay * (2 ** (attempt - 1)) + random.uniform(0, 0.5))
            logger.warning("retrying_operation", attempt=attempt, sleep_s=sleep_time, error=str(exc))
            await asyncio.sleep(sleep_time)
```
