# ♻️ REUSABLE COMPONENTS — Extractable Modules for Future Projects

**Purpose:** Identify every component in LeadIQ-AI that can be extracted into a reusable package.

---

## Component Inventory

| # | Component | Source Location | Reusability | Extraction Difficulty | Priority |
|---|---|---|---|---|---|
| 1 | Input Validator | `n8n/v1/node_02_validate_lead.js` | High | Easy | P0 |
| 2 | Data Normalizer | `n8n/v1/node_03_normalize_lead.js` | High | Easy | P0 |
| 3 | LLM API Client | `n8n/v1/node_05_call_llm_api.js` | High | Medium | P0 |
| 4 | LLM Output Parser | `n8n/v1/node_06_parse_llm_json.js` | High | Easy | P0 |
| 5 | Prompt Builder | `n8n/v1/node_04_build_prompt.js` | Medium | Easy | P1 |
| 6 | Reservation RPC System | `supabase/migrations/*` | High | Medium | P0 |
| 7 | Schema Validator | `scripts/validate_schema.py` | High | Easy | P1 |
| 8 | Test Data Generator | `scripts/generate_test_leads.py` | Medium | Easy | P1 |
| 9 | Webhook Response Builder | `n8n/v1/node_11_build_response.js` | Medium | Medium | P2 |
| 10 | Sheets Logger/Flattener | `n8n/v1/node_08_sheets_logger.js` | Medium | Easy | P2 |
| 11 | Routing Engine | `n8n/v1/node_07_prepare_routing_metadata.js` | Medium | Easy | P1 |
| 12 | Docker Compose Template | `docker-compose.yml` | High | Easy | P0 |
| 13 | Environment Config Template | `.env.example` | High | Easy | P0 |
| 14 | Database Test Suite | `supabase/tests/001_reservation_and_recovery.sql` | High | Easy | P1 |
| 15 | JS Test Runner | `tests/run_tests.js` | Medium | Easy | P2 |

---

## Detailed Component Specifications

### 1. Input Validator (Reusable)

**Current:** Validates webhook payload fields (name, email, company, message) with regex email validation.

**Reusable interface:**
```javascript
// @leadiq/validator
function validatePayload(schema, payload) → { valid: boolean, errors: string[] }

// Schema definition:
const schema = {
  name: { required: true, type: 'string', minLength: 1 },
  email: { required: true, type: 'string', pattern: /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/ },
  company: { required: true, type: 'string', minLength: 1 },
  message: { required: true, type: 'string', minLength: 1 }
};
```

**Extraction effort:** 2 hours  
**Impact:** Reusable across all webhook-based projects

---

### 2. Data Normalizer (Reusable)

**Current:** Normalizes email (lowercase, trim), generates correlation IDs, standardizes empty fields.

**Reusable interface:**
```javascript
// @leadiq/normalizer
function normalizePayload(payload, config) → normalizedPayload

// Config:
{
  idPrefix: 'LEAD',           // Prefix for generated IDs
  correlationPrefix: 'CORR',  // Prefix for correlation IDs
  emailField: 'email',        // Which field to normalize as email
  defaultValues: {             // Defaults for missing fields
    country: 'Unknown',
    source: 'website'
  }
}
```

**Extraction effort:** 2 hours  
**Impact:** Every project needs data normalization at ingress

---

### 3. LLM API Client (Highly Reusable)

**Current:** Calls Gemini API with configurable model/endpoint, handles errors, extracts text from response.

**Reusable interface:**
```javascript
// @leadiq/llm-client
class LLMClient {
  constructor(config: { apiUrl, apiKey, model, timeout, maxRetries })
  async generate(prompt: string, options?: { temperature, maxTokens }) → string
  async generateJSON(prompt: string, schema: JSONSchema) → object
}
```

**Extraction effort:** 4 hours (add retry logic, model abstraction, response caching)  
**Impact:** Required for every AI project. Build once, use everywhere.

**Enhancements needed:**
- Add retry with exponential backoff
- Add model fallback chain (primary → secondary model)
- Add response caching (hash prompt → cache result)
- Add token usage tracking
- Support multiple providers (Gemini, OpenAI, Anthropic)

---

### 4. LLM Output Parser (Reusable)

**Current:** Parses JSON from LLM response, strips markdown, validates against schema, reconciles priorities.

**Reusable interface:**
```javascript
// @leadiq/llm-parser
function parseLLMJSON(response: string, schema: ValidationSchema) → { data, warnings, errors }

// Handles:
// - Raw JSON
// - JSON wrapped in ```json blocks
// - JSON with trailing text
// - Type coercion (string "95" → number 95)
// - Enum validation
// - Length constraints
```

**Extraction effort:** 2 hours  
**Impact:** Every LLM integration needs robust output parsing

---

### 5. Reservation / Deduplication System (Highly Reusable)

**Current:** PostgreSQL RPC-based reservation system with advisory locks, fencing tokens, lease expiry, and state machines.

**Reusable interface:**
```sql
-- @leadiq/reservation-engine
-- Generic version:
reserve_item_v1(identifier, request_id, payload) → {action, owner_token, ...}
complete_item_v1(identifier, owner_token, result) → {success}
get_status_v1(identifier) → {status, result}
```

**Extraction effort:** 8 hours (generalize from email-specific to any identifier)  
**Impact:** Any system with deduplication, idempotency, or distributed locking needs this

---

### 6. Docker Compose Template (Reusable)

**Current:** Well-structured Compose file with environment variable passthrough, named volumes, and comments.

**Reusable template:**
```yaml
# Template for AI SaaS projects
services:
  app:
    image: ${APP_IMAGE}
    ports: ["${APP_PORT}:${APP_PORT}"]
    environment:
      - APP_ENV=${APP_ENV:-development}
      # ... env var passthrough pattern
    volumes:
      - app_data:/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:${APP_PORT}/health"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  app_data:
    external: true
```

**Extraction effort:** 1 hour  
**Impact:** Consistent Docker setup across all projects

---

### 7. Schema Validator (Python — Reusable)

**Current:** Validates JSON payloads against JSON Schema Draft 7.

**Reusable interface:**
```python
# @leadiq/schema-validator
def validate_payload(data: dict | list, schema: dict, strict: bool = False) -> ValidationResult
# Returns: ValidationResult { total: int, errors: list[str], valid: bool }
```

**Extraction effort:** 1 hour  
**Impact:** Standard validation tool for any JSON-based API

---

### 8. Test Data Generator (Python — Reusable)

**Current:** Generates synthetic lead data with configurable tier (hot/warm/cold/mixed).

**Reusable interface:**
```python
# @leadiq/test-generator
def generate_test_data(count: int, scenario: str, schema: dict) -> list[dict]
# Configurable fields, message templates, and scenario distributions
```

**Extraction effort:** 2 hours (generalize from lead-specific to any schema)  
**Impact:** Every project needs test data generation

---

## Recommended Package Structure

```
@leadiq/core/
├── validator/          # Input validation
├── normalizer/         # Data normalization
├── llm-client/         # LLM API client (multi-provider)
├── llm-parser/         # LLM output parsing and validation
├── reservation/        # Deduplication and reservation engine
├── logger/             # Structured logging
├── error-handler/      # Error middleware
├── config/             # Environment config loader
├── test-utils/         # Test data generation and helpers
└── templates/
    ├── docker-compose/   # Docker Compose templates
    ├── env/              # .env.example templates
    ├── migrations/       # Database migration templates
    └── prompts/          # AI prompt templates
```

---

## Extraction Priority Roadmap

| Phase | Components | Time | Impact |
|---|---|---|---|
| Phase 1 | LLM Client, LLM Parser, Docker Template, Env Template | 8 hours | Immediate reuse in next project |
| Phase 2 | Validator, Normalizer, Reservation Engine | 12 hours | Core infrastructure for all webhook projects |
| Phase 3 | Schema Validator, Test Generator, Logger | 8 hours | Developer productivity tooling |
| Phase 4 | Error Handler, Config Loader, Monitoring | 8 hours | Production readiness accelerator |

**Total extraction effort:** ~36 hours  
**Estimated time saved per future project:** 40–60 hours  
**ROI:** Positive after the first reuse
