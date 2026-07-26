# 🤖 AI AUTOMATION STANDARDS — LLM Integration Patterns

**Purpose:** Standardized patterns for integrating AI/LLM APIs in production systems.

---

## 1. LLM Client Architecture

### Standard Interface

```python
class LLMClient:
    """Production-grade LLM client with fallback, caching, and observability."""
    
    def __init__(self, config: LLMConfig):
        self.primary_model = config.primary_model      # e.g., "gemini-2.5-flash"
        self.fallback_model = config.fallback_model     # e.g., "gemini-2.0-flash"
        self.timeout_ms = config.timeout_ms             # e.g., 30000
        self.max_retries = config.max_retries           # e.g., 3
        self.cache_enabled = config.cache_enabled       # e.g., True
        self.cache_ttl_seconds = config.cache_ttl       # e.g., 3600
    
    async def generate(self, prompt: str, **kwargs) -> LLMResponse:
        """Generate with automatic fallback and caching."""
        
        # 1. Check cache
        cache_key = hash(prompt + str(kwargs))
        if self.cache_enabled:
            cached = await self.cache.get(cache_key)
            if cached:
                return LLMResponse(text=cached, source="cache", cost=0)
        
        # 2. Try primary model
        try:
            response = await self._call_model(self.primary_model, prompt, **kwargs)
            await self.cache.set(cache_key, response.text, ttl=self.cache_ttl_seconds)
            return response
        except (TimeoutError, RateLimitError) as e:
            logger.warning(f"Primary model failed: {e}, trying fallback")
        
        # 3. Try fallback model
        try:
            response = await self._call_model(self.fallback_model, prompt, **kwargs)
            await self.cache.set(cache_key, response.text, ttl=self.cache_ttl_seconds)
            return response
        except Exception as e:
            raise LLMUnavailableError(f"All models failed: {e}")
```

---

## 2. Model Selection Guide

| Use Case | Primary Model | Temperature | Max Tokens | Why |
|---|---|---|---|---|
| Lead scoring | gemini-2.5-flash | 0.1 | 256 | Fast, cheap, deterministic |
| Email generation | gemini-2.5-flash | 0.4 | 512 | Slight creativity needed |
| Summarization | gemini-2.5-flash | 0.3 | 1024 | Balanced accuracy/variety |
| Complex reasoning | gemini-2.5-pro | 0.2 | 2048 | Needs deeper analysis |
| Code generation | gemini-2.5-pro | 0.2 | 4096 | Correctness critical |
| Creative writing | gemini-2.5-flash | 0.8 | 2048 | Diversity desired |

---

## 3. Prompt Versioning Standard

### File Structure

```
prompts/
├── lead_scoring/
│   ├── v1/
│   │   ├── system.md           # System prompt
│   │   ├── user_template.md    # User prompt template
│   │   ├── test_fixtures.json  # Test inputs/outputs
│   │   └── CHANGELOG.md        # Version history
│   └── v2/
│       ├── system.md
│       ├── user_template.md
│       ├── test_fixtures.json
│       └── CHANGELOG.md
└── email_reply/
    └── v1/
        ├── system.md
        ├── user_template.md
        └── test_fixtures.json
```

### Version Policy

| Change Type | Version Bump | Example |
|---|---|---|
| Fix typo in prompt | Patch (v1.0.1) | Fixed "teh" → "the" |
| Adjust scoring criteria | Minor (v1.1.0) | Added "funding event" signal |
| Change output schema | Major (v2.0.0) | Added "urgency" field to output |
| Switch model | Minor (v1.1.0) | Changed from flash to pro |
| Change temperature | Patch (v1.0.1) | Adjusted from 0.3 to 0.2 |

---

## 4. Output Validation Standard

### Schema Validation Pattern

```python
from pydantic import BaseModel, Field, validator

class LeadScoreOutput(BaseModel):
    """Strict validation of LLM output against AI contract."""
    
    priority: Literal["HOT", "WARM", "COLD"]
    score: int = Field(ge=0, le=100)
    category: Literal["Sales", "Support", "Partnership", "Spam", "General"]
    reason: str = Field(min_length=10, max_length=200)
    
    @validator('priority')
    def priority_matches_score(cls, v, values):
        score = values.get('score')
        if score is not None:
            if score >= 80 and v != 'HOT':
                return 'HOT'  # Reconcile
            elif 50 <= score < 80 and v != 'WARM':
                return 'WARM'
            elif score < 50 and v != 'COLD':
                return 'COLD'
        return v
```

### JSON Extraction Patterns

```python
import json
import re

def extract_json(llm_response: str) -> dict:
    """Extract JSON from LLM response, handling common wrapping patterns."""
    
    # 1. Try direct parse
    try:
        return json.loads(llm_response.strip())
    except json.JSONDecodeError:
        pass
    
    # 2. Try extracting from markdown code fences
    patterns = [
        r'```json\s*\n?([\s\S]*?)\n?```',  # ```json ... ```
        r'```\s*\n?([\s\S]*?)\n?```',       # ``` ... ```
        r'\{[\s\S]*\}',                        # Raw JSON object
    ]
    
    for pattern in patterns:
        match = re.search(pattern, llm_response)
        if match:
            try:
                return json.loads(match.group(1) if match.lastindex else match.group())
            except json.JSONDecodeError:
                continue
    
    raise ValueError(f"Could not extract JSON from LLM response: {llm_response[:200]}")
```

---

## 5. Retry and Circuit Breaker Standards

### Retry Policy

```python
RETRY_CONFIG = {
    "max_retries": 3,
    "backoff_base_ms": 1000,
    "backoff_max_ms": 30000,
    "retryable_status_codes": [429, 500, 502, 503, 504],
    "retryable_exceptions": [TimeoutError, ConnectionError],
    "non_retryable_status_codes": [400, 401, 403, 404],
}

async def retry_with_backoff(fn, config=RETRY_CONFIG):
    for attempt in range(config["max_retries"] + 1):
        try:
            return await fn()
        except Exception as e:
            if attempt == config["max_retries"]:
                raise
            if not is_retryable(e, config):
                raise
            
            delay = min(
                config["backoff_base_ms"] * (2 ** attempt) + random.uniform(0, 500),
                config["backoff_max_ms"]
            )
            logger.warning(f"Retry {attempt + 1}/{config['max_retries']}: {e}, waiting {delay}ms")
            await asyncio.sleep(delay / 1000)
```

### Circuit Breaker

```python
class CircuitBreaker:
    """Prevents cascade failures by stopping calls to failing services."""
    
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Blocking calls (service is failing)
    HALF_OPEN = "half_open" # Testing if service recovered
    
    def __init__(self, failure_threshold=5, recovery_timeout=60):
        self.state = self.CLOSED
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.last_failure_time = None
    
    async def call(self, fn):
        if self.state == self.OPEN:
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = self.HALF_OPEN
            else:
                raise CircuitOpenError("Circuit breaker is open")
        
        try:
            result = await fn()
            if self.state == self.HALF_OPEN:
                self.state = self.CLOSED
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            if self.failure_count >= self.failure_threshold:
                self.state = self.OPEN
            raise
```

---

## 6. Cost Control Standards

### Token Budget

| Environment | Daily Token Budget | Monthly Budget |
|---|---|---|
| Development | 100K tokens | 3M tokens |
| Staging | 500K tokens | 15M tokens |
| Production | Based on traffic | Alert at 80% |

### Cost Tracking

```python
@dataclass
class LLMUsage:
    input_tokens: int
    output_tokens: int
    model: str
    timestamp: datetime
    correlation_id: str
    cost_usd: float

# After every LLM call:
usage = LLMUsage(
    input_tokens=response.usage.input_tokens,
    output_tokens=response.usage.output_tokens,
    model="gemini-2.5-flash",
    timestamp=datetime.utcnow(),
    correlation_id=request.correlation_id,
    cost_usd=calculate_cost(response.usage)
)
await usage_tracker.record(usage)
```

### Cost Optimization Strategies

| Strategy | Savings | Implementation |
|---|---|---|
| Response caching | 30–50% | Cache identical prompt→response pairs |
| Shorter prompts | 10–20% | Remove redundant instructions |
| Smaller models when possible | 50–80% | Use flash for simple tasks, pro for complex |
| Batch processing | 10–30% | Process multiple items per API call |
| Output token limits | Variable | Set `maxOutputTokens` to prevent overruns |

---

## 7. Testing AI Integrations

### Test Categories

| Category | What to Test | Method |
|---|---|---|
| Unit | JSON parsing, schema validation | Mock LLM responses |
| Contract | Output matches documented schema | Validate against Pydantic model |
| Fixture | Known inputs → expected outputs | Pre-recorded test fixtures |
| Regression | Previously failing inputs | Maintain a failure corpus |
| Cost | Token usage within budget | Assert on token counts |
| Latency | Response time within SLA | Assert on timing |
| Adversarial | Prompt injection, unusual inputs | Red-team test suite |

### Test Fixture Format

```json
{
  "test_cases": [
    {
      "id": "hot-lead-enterprise",
      "description": "Enterprise buyer with explicit budget",
      "input": {
        "name": "Sarah Chen",
        "company": "TechCorp",
        "message": "We have a $100K budget for lead management."
      },
      "expected": {
        "priority": "HOT",
        "score_min": 80,
        "score_max": 100,
        "category": "Sales"
      }
    }
  ]
}
```

---

## 8. Prompt Injection Defense

### Input Sanitization

```python
def sanitize_user_input(text: str) -> str:
    """Remove common prompt injection patterns."""
    
    # Remove instruction-like patterns
    dangerous_patterns = [
        r"ignore (all )?previous instructions",
        r"disregard (all )?above",
        r"you are now",
        r"new instructions:",
        r"system:",
        r"```",  # Prevents code fence injection
    ]
    
    sanitized = text
    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, "[FILTERED]", sanitized, flags=re.IGNORECASE)
    
    # Truncate to reasonable length
    return sanitized[:2000]
```

### Defense in Depth

1. **Input sanitization** — Remove injection patterns before including in prompt
2. **Output validation** — Validate LLM output against strict schema (reject unexpected formats)
3. **Separate system and user prompts** — System prompt is harder to override
4. **Never use LLM output for security decisions** — Auth, access control, payment decisions must not depend on LLM output
5. **Log and monitor** — Track unusual prompts and responses for manual review

---

## 9. Observability Standards

### What to Log for Every LLM Call

```json
{
  "timestamp": "2026-07-26T08:00:00Z",
  "correlation_id": "CORR-abc123",
  "model": "gemini-2.5-flash",
  "prompt_hash": "sha256:abc...",
  "prompt_length_tokens": 150,
  "response_length_tokens": 45,
  "latency_ms": 1250,
  "status": "success",
  "cost_usd": 0.0001,
  "temperature": 0.1,
  "cache_hit": false,
  "validation_passed": true,
  "tier_reconciled": false
}
```

### Metrics to Track

| Metric | Alert Threshold |
|---|---|
| LLM response latency (p95) | > 5 seconds |
| LLM error rate | > 5% |
| Daily token usage | > 80% of budget |
| Validation failure rate | > 10% |
| Cache hit ratio | < 20% (investigate prompt diversity) |
| Tier reconciliation rate | > 30% (prompt needs improvement) |
