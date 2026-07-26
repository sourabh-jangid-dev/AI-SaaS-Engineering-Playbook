# ⚡ PERFORMANCE GUIDE — Optimization Standards for AI SaaS

**Derived From:** LeadIQ-AI audit findings + production performance patterns

---

## 1. Performance Audit Findings (LeadIQ-AI)

| # | Finding | Impact | Current State | Recommendation |
|---|---|---|---|---|
| PERF-001 | No latency measurement | Invisible bottlenecks | TEST_RESULTS.md: "Not measured" | Add timing instrumentation |
| PERF-002 | Synchronous LLM call in request path | Client blocks 1–3 seconds | Webhook → Gemini → Response | Use async processing |
| PERF-003 | No LLM response caching | Duplicate scoring costs money and time | Every request hits Gemini | Cache identical prompts |
| PERF-004 | Full payload sent to Google Sheets | Unnecessary network overhead | All lead fields flattened to Sheets | Send only essential fields |
| PERF-005 | No connection pooling | New HTTP connection per RPC call | Each n8n execution opens new connection | Use persistent connections |
| PERF-006 | No database query optimization | Unknown query performance | No EXPLAIN ANALYZE evidence | Profile all queries |
| PERF-007 | No pagination for data retrieval | Memory grows with data size | All results loaded at once | Add LIMIT/OFFSET |
| PERF-008 | Advisory lock contention possible | Serialization under high load | `pg_advisory_xact_lock` per email | Monitor lock wait times |

---

## 2. Performance Targets

| Metric | Target (MVP) | Target (Scale) | How to Measure |
|---|---|---|---|
| Webhook response time (p50) | < 2 seconds | < 500ms (async) | Request timing middleware |
| Webhook response time (p95) | < 5 seconds | < 1 second (async) | Request timing middleware |
| LLM call latency (p50) | < 1.5 seconds | < 1.5 seconds | LLM client timing |
| Database RPC latency (p50) | < 50ms | < 50ms | Query timing |
| Throughput | 100 leads/hour | 1,000 leads/hour | Request counter |
| Error rate | < 1% | < 0.1% | Error counter |
| LLM cache hit rate | > 30% | > 50% | Cache metrics |

---

## 3. Optimization Strategies

### Strategy 1: Async Processing (Highest Impact)

**Current:** Client → Webhook → Validate → Normalize → Reserve → LLM → Complete → Integrations → Response  
**Problem:** Client waits 2–5 seconds for the entire pipeline.

**Optimized:**
```
Phase 1 (synchronous, <200ms):
  Client → Webhook → Validate → Normalize → Reserve → Return 202 Accepted

Phase 2 (asynchronous, background):
  Worker → LLM Call → Complete → Integrations

Phase 3 (callback or polling):
  Client polls GET /leads/{id}/status
  OR client receives webhook callback
```

**Implementation:**
```python
@app.post("/webhook/leads")
async def receive_lead(lead: LeadInput, background_tasks: BackgroundTasks):
    # Validate and reserve (fast, <200ms)
    reservation = await reserve_lead(lead)
    
    if reservation.action in ("DUPLICATE_COMPLETED", "DUPLICATE_IN_FLIGHT"):
        return JSONResponse(status_code=200, content=reservation.to_dict())
    
    # Queue async processing
    background_tasks.add_task(process_lead_async, reservation)
    
    # Return immediately
    return JSONResponse(
        status_code=202,
        content={
            "accepted": True,
            "lead_id": reservation.lead_id,
            "status_url": f"/api/v1/leads/{reservation.lead_id}/status"
        }
    )
```

**Impact:** Response time drops from 2–5 seconds to <200ms.

---

### Strategy 2: LLM Response Caching

**Problem:** Identical or very similar messages score identically but each incurs a full LLM API call.

**Implementation:**
```python
import hashlib
from redis import Redis

class LLMCache:
    def __init__(self, redis: Redis, ttl_seconds: int = 3600):
        self.redis = redis
        self.ttl = ttl_seconds
    
    def cache_key(self, prompt: str) -> str:
        return f"llm:v1:{hashlib.sha256(prompt.encode()).hexdigest()}"
    
    async def get(self, prompt: str) -> dict | None:
        cached = await self.redis.get(self.cache_key(prompt))
        return json.loads(cached) if cached else None
    
    async def set(self, prompt: str, result: dict):
        await self.redis.setex(
            self.cache_key(prompt),
            self.ttl,
            json.dumps(result)
        )
```

**Impact:** 30–50% reduction in LLM API calls and costs.

---

### Strategy 3: Database Query Optimization

**Current indexes (from schema):**
```sql
-- Already created:
leads(email_normalized)
leads(correlation_id)
leads(status)
leads(qualification_status)
lead_reservations(lease_until)
lead_events(lead_id, created_at)
```

**Missing indexes (add for performance):**
```sql
-- Composite index for reservation lookups
CREATE INDEX CONCURRENTLY idx_reservations_email_status
  ON lead_reservations(email_normalized, status);

-- Partial index for active reservations
CREATE INDEX CONCURRENTLY idx_reservations_active
  ON lead_reservations(email_normalized)
  WHERE status = 'processing';

-- Partial index for recovery scanning
CREATE INDEX CONCURRENTLY idx_reservations_expired
  ON lead_reservations(lease_until)
  WHERE status = 'processing';
```

---

### Strategy 4: Connection Pooling

**Problem:** Each n8n HTTP Request node opens a new TCP connection to Supabase.

**Solution (for custom API service):**
```python
from httpx import AsyncClient

# Create a persistent connection pool
http_client = AsyncClient(
    base_url=settings.SUPABASE_URL,
    timeout=10.0,
    limits=httpx.Limits(
        max_connections=20,
        max_keepalive_connections=10
    ),
    headers={
        "apikey": settings.SUPABASE_SERVICE_ROLE_KEY,
        "Authorization": f"Bearer {settings.SUPABASE_SERVICE_ROLE_KEY}",
        "Content-Type": "application/json"
    }
)
```

---

### Strategy 5: Payload Size Optimization

**Problem:** Full lead payload sent to Google Sheets API.

**Solution:** Send only essential fields:
```python
SHEETS_FIELDS = [
    "lead_id", "received_at", "name", "email", "company",
    "priority", "score", "category", "queue"
]

def flatten_for_sheets(lead: dict) -> dict:
    return {k: lead.get(k) for k in SHEETS_FIELDS}
```

---

## 4. Performance Testing Standards

### Load Testing

```python
# Using locust for load testing
from locust import HttpUser, task, between

class LeadSubmitter(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def submit_lead(self):
        self.client.post("/webhook/leads", json={
            "name": f"Load Test User {random.randint(1, 10000)}",
            "email": f"load-test-{random.randint(1, 10000)}@example.com",
            "company": "Load Test Corp",
            "message": "This is a load test submission."
        })
```

### Benchmark Thresholds

| Test | Pass Criteria | Fail Criteria |
|---|---|---|
| Single request latency | < 3 seconds | > 5 seconds |
| Concurrent 10 requests | All complete within 10 seconds | Any request > 15 seconds |
| Concurrent 50 requests | p95 < 5 seconds | p95 > 10 seconds |
| Sustained 100 RPM for 10 minutes | Error rate < 1% | Error rate > 5% |
| Memory usage under load | < 500MB | > 1GB |
| Database connections | < 20 active | > 50 active |

---

## 5. Monitoring & Alerting

### Key Metrics to Track

```python
# Instrument every pipeline stage
import time

class PipelineMetrics:
    async def measure(self, stage: str, fn):
        start = time.perf_counter()
        try:
            result = await fn()
            duration_ms = (time.perf_counter() - start) * 1000
            
            metrics.histogram(f"pipeline.{stage}.duration_ms", duration_ms)
            metrics.counter(f"pipeline.{stage}.success")
            
            return result
        except Exception as e:
            duration_ms = (time.perf_counter() - start) * 1000
            
            metrics.histogram(f"pipeline.{stage}.duration_ms", duration_ms)
            metrics.counter(f"pipeline.{stage}.error")
            
            raise
```

### Alert Rules

| Metric | Warning | Critical | Action |
|---|---|---|---|
| Response time p95 | > 3s | > 10s | Scale up, check external APIs |
| Error rate | > 1% | > 5% | Investigate, consider circuit breaker |
| LLM latency | > 3s | > 10s | Check provider status |
| Database connections | > 70% | > 90% | Scale database, check connection leaks |
| Disk usage | > 70% | > 90% | Archive old data, increase storage |
| Memory usage | > 70% | > 90% | Check for memory leaks, scale up |

---

## 6. Cost Performance

### LLM Cost Optimization

| Model | Input Cost (per 1M tokens) | Output Cost (per 1M tokens) | Use Case |
|---|---|---|---|
| gemini-2.5-flash | ~$0.15 | ~$0.60 | Default for classification |
| gemini-2.0-flash | ~$0.075 | ~$0.30 | Fallback, simpler tasks |
| gemini-2.5-pro | ~$1.25 | ~$5.00 | Complex reasoning only |

### Cost Projections

| Volume | Monthly LLM Cost (no cache) | Monthly LLM Cost (50% cache) |
|---|---|---|
| 100 leads/day | ~$0.45 | ~$0.23 |
| 1,000 leads/day | ~$4.50 | ~$2.25 |
| 10,000 leads/day | ~$45.00 | ~$22.50 |

*Estimated based on ~200 input tokens + ~50 output tokens per lead using gemini-2.5-flash.*

---

## 7. Scalability Roadmap

| Stage | Leads/Day | Bottleneck | Fix |
|---|---|---|---|
| Current | < 100 | None | N/A |
| 100–500 | 500 | Synchronous processing | Move to async (Strategy 1) |
| 500–2,000 | 2,000 | Single n8n instance | Add API service + workers |
| 2,000–10,000 | 10,000 | Database connections | Connection pooling + read replicas |
| 10,000+ | 10,000+ | Single database | Partitioning + multi-region |
