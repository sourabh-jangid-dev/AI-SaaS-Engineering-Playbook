# 📘 ENGINEERING PLAYBOOK — AI SaaS Projects

**Version:** 1.0.0  
**Status:** Living Document  
**Derived From:** LeadIQ-AI Production Audit (2026-07-26)

> This is the engineering bible for all future AI SaaS projects. Every standard below was derived from real production incidents, debugging sessions, and architectural lessons learned.

---

## 1. Planning Methodology

### Before Writing Any Code

| Step | Deliverable | Time Budget | Why |
|---|---|---|---|
| Problem Statement | 1-page problem definition | 2 hours | Prevents building the wrong thing |
| User Stories | User-facing acceptance criteria | 4 hours | Drives scope decisions |
| Architecture Decision Records | ADR per major tech choice | 4 hours | Prevents "why did we choose X?" 3 months later |
| API Contract | OpenAPI/JSON Schema spec | 4 hours | Frontend and backend can work in parallel |
| Database Schema | ERD + migration scripts | 4 hours | Schema changes are expensive after launch |
| Wireframes | Low-fidelity UI sketches | 2 hours | Even for headless systems, sketch the data flow |
| Risk Analysis | Risk matrix with mitigations | 2 hours | Identifies unknown unknowns early |

**Estimated planning time:** 22 hours (saves 40+ hours of rework later)

### Sprint Structure (1-week sprints)

```
Monday:    Planning + Design Review
Tue–Thu:   Build + Test
Friday:    Demo + Retrospective + Documentation
```

---

## 2. Architecture Process

### Decision Framework

For every technology decision, complete this template:

```markdown
## ADR-XXX: [Decision Title]
**Status:** Proposed | Accepted | Deprecated
**Context:** What is the problem?
**Decision:** What did we decide?
**Alternatives:** What did we NOT choose and why?
**Consequences:** What are the tradeoffs?
**Review Date:** When should we revisit?
```

### Architecture Layers (Mandatory for AI SaaS)

```
┌──────────────────────────────────────────┐
│  Ingress Layer (API Gateway / Webhook)   │  Rate limiting, auth, validation
├──────────────────────────────────────────┤
│  Orchestration Layer (n8n / FastAPI)     │  Business logic, routing, state
├──────────────────────────────────────────┤
│  AI Layer (LLM APIs / RAG)              │  Prompt management, model routing
├──────────────────────────────────────────┤
│  Data Layer (PostgreSQL / Supabase)      │  ACID state, event sourcing
├──────────────────────────────────────────┤
│  Integration Layer (Slack/Gmail/Sheets)  │  Async dispatch, retry, status
├──────────────────────────────────────────┤
│  Observability Layer (Logs/Metrics)      │  Structured logging, alerting
└──────────────────────────────────────────┘
```

---

## 3. Folder Structure Standards

```
project-root/
├── .github/
│   ├── workflows/          # CI/CD pipelines
│   ├── ISSUE_TEMPLATE/     # Bug/feature templates
│   └── PULL_REQUEST_TEMPLATE.md
├── src/                    # Application source code
│   ├── api/                # API routes and handlers
│   ├── services/           # Business logic services
│   ├── models/             # Data models and schemas
│   ├── integrations/       # Third-party service clients
│   ├── prompts/            # AI prompt templates (versioned)
│   ├── middleware/         # Auth, logging, error handling
│   └── utils/              # Shared utilities
├── tests/
│   ├── unit/               # Unit tests
│   ├── integration/        # Integration tests
│   └── fixtures/           # Test data
├── migrations/             # Database migrations (numbered)
├── docs/
│   ├── architecture/       # Architecture diagrams and ADRs
│   ├── api/                # API documentation
│   ├── runbooks/           # Operational runbooks
│   └── decisions/          # Decision records
├── scripts/                # Development and deployment scripts
├── deploy/
│   ├── docker/             # Dockerfiles
│   └── k8s/                # Kubernetes manifests (if applicable)
├── .env.example            # Environment template (NO secrets)
├── docker-compose.yml      # Local development stack
├── Makefile                # Common commands
└── README.md               # Project overview
```

**Rules:**
- No business logic in the root directory
- No test data in production directories
- No archive/debugging artifacts in the repository
- Every directory must have a purpose documented in its README

---

## 4. Database Design Standards

### Schema Principles

1. **Always use migrations** — never modify schemas manually
2. **Always add indexes** — for every column used in WHERE, JOIN, or ORDER BY
3. **Always use constraints** — CHECK constraints enforce business rules at the database level
4. **Always use timestamps** — `created_at` and `updated_at` on every table
5. **Never use `TEXT` without length constraints** — add CHECK constraints for string lengths
6. **Always separate concerns** — one table per entity, use foreign keys
7. **Version your RPC functions** — `function_v1`, `function_v2` enables backward compatibility
8. **Use SECURITY DEFINER** — control access through functions, not direct table access

### Migration Naming Convention

```
YYYYMMDDHHMMSS_verb_noun.sql
Example: 20260720000100_create_operational_schema.sql
```

---

## 5. API Standards

### REST API Design

| Rule | Example |
|---|---|
| Use nouns, not verbs | `/leads` not `/getLeads` |
| Use plural resource names | `/leads` not `/lead` |
| Version in the URL | `/api/v1/leads` |
| Use HTTP status codes correctly | 201 for creation, 400 for validation, 401 for auth, 409 for conflict |
| Return consistent response envelopes | `{ "data": {}, "meta": {}, "errors": [] }` |
| Include correlation IDs | Every request and response must carry a trace ID |
| Document rate limits in headers | `X-RateLimit-Remaining`, `X-RateLimit-Reset` |

### Webhook Standards

1. **Always validate webhook signatures** — use HMAC-SHA256
2. **Always respond quickly** — return 202 Accepted and process asynchronously
3. **Always implement idempotency** — use idempotency keys to prevent duplicate processing
4. **Always log the raw payload** — before any transformation
5. **Always have a health check endpoint** — `/health` returning `200 OK`

---

## 6. AI Integration Standards

### Prompt Engineering

1. **Store prompts as versioned files** — not inline in code
2. **Separate system prompt from user template** — allows independent iteration
3. **Define output schema explicitly** — include JSON schema in the prompt
4. **Test all prompts against a fixture set** — minimum 10 diverse test cases
5. **Track prompt version history** — every change gets a version bump

### LLM API Calls

1. **Always set temperature explicitly** — `0.2` for deterministic tasks, `0.7` for creative tasks
2. **Always set max output tokens** — prevents runaway responses and cost overruns
3. **Always implement timeout handling** — 30-second maximum for synchronous calls
4. **Always validate LLM output** — never trust the model to return valid JSON
5. **Always implement fallback** — if primary model fails, try a secondary model
6. **Always log token usage** — track input/output tokens for cost monitoring

---

## 7. Testing Standards

### Test Pyramid

```
         ┌─────────┐
         │  E2E    │  < 10% — Full pipeline tests
         ├─────────┤
         │ Integr. │  ~30% — API + DB integration
         ├─────────┤
         │  Unit   │  > 60% — Function-level tests
         └─────────┘
```

### Minimum Coverage Requirements

| Component | Minimum Coverage | Tool |
|---|---|---|
| API endpoints | 90% | pytest / jest |
| Database functions | 100% | pgTAP |
| AI prompt outputs | 100% of fixture set | Custom test runner |
| Business logic | 80% | jest / pytest |
| Error paths | 100% | Explicit error scenario tests |

### Test Before Merge Checklist

- [ ] All existing tests pass
- [ ] New code has corresponding tests
- [ ] Edge cases are covered (empty input, null values, Unicode)
- [ ] Error paths are tested (API timeout, invalid response, auth failure)
- [ ] Performance hasn't regressed (response time within bounds)

---

## 8. Deployment Standards

### Pre-Deployment Checklist

- [ ] All tests pass in CI
- [ ] Environment variables are configured
- [ ] Database migrations are ready to apply
- [ ] Rollback plan is documented
- [ ] Health check endpoint responds
- [ ] Monitoring alerts are configured
- [ ] No secrets in code or configuration files
- [ ] Docker image is built and tagged with version

### Environment Strategy

| Environment | Purpose | Data | Deployed By |
|---|---|---|---|
| Local | Development | Seed/fake data | Developer |
| Staging | Pre-production testing | Anonymized production data | CI/CD |
| Production | Live traffic | Real data | CI/CD with approval gate |

---

## 9. Security Standards

### Secrets Management

1. **Never store secrets in code** — use environment variables or a secrets manager
2. **Rotate keys every 90 days** — set calendar reminders
3. **Use pre-commit hooks** — install `gitleaks` or `trufflehog`
4. **Separate secrets by environment** — dev/staging/prod keys must be different
5. **Audit secret access** — log when secrets are read or used

### API Security

1. **Always authenticate API endpoints** — API key, JWT, or OAuth2
2. **Always rate limit** — prevent abuse and cost overruns
3. **Always validate input** — never trust client-submitted data
4. **Always use HTTPS** — no exceptions, even for internal services
5. **Never expose internal errors** — return generic messages in production

---

## 10. Monitoring Standards

### What to Monitor

| Metric | Alert Threshold | Why |
|---|---|---|
| API response time (p95) | > 3 seconds | User experience degradation |
| Error rate | > 1% of requests | System health |
| LLM API token usage | > 80% of budget | Cost control |
| Database connection pool | > 80% utilized | Capacity planning |
| Webhook delivery rate | < 99% | Integration reliability |
| Queue depth | > 100 pending | Processing bottleneck |

### Structured Logging Format

```json
{
  "timestamp": "2026-07-26T08:00:00Z",
  "level": "info",
  "service": "lead-qualifier",
  "correlation_id": "CORR-abc123",
  "event": "lead_qualified",
  "lead_id": "LEAD-xyz",
  "score": 85,
  "tier": "HOT",
  "duration_ms": 1250,
  "model": "gemini-2.5-flash"
}
```

---

## 11. Definition of Done

A feature is "done" when ALL of the following are true:

- [ ] Code is written and reviewed
- [ ] Unit tests pass with ≥80% coverage
- [ ] Integration tests pass
- [ ] API documentation is updated
- [ ] Database migrations are tested
- [ ] Security review is completed
- [ ] Performance is within acceptable bounds
- [ ] Monitoring and alerting are configured
- [ ] Runbook is written for operational procedures
- [ ] Demo has been recorded or given to stakeholders

---

## 12. Code Review Checklist

- [ ] Does the code solve the stated problem?
- [ ] Are there any security vulnerabilities?
- [ ] Are error cases handled?
- [ ] Is the code readable without comments?
- [ ] Are there unnecessary dependencies?
- [ ] Is there duplicate code that should be extracted?
- [ ] Are environment variables used instead of hardcoded values?
- [ ] Are tests included and passing?
- [ ] Is documentation updated?
- [ ] Is logging appropriate (not too verbose, not too sparse)?

---

## 13. Release Checklist

- [ ] Version number is bumped (semver)
- [ ] CHANGELOG is updated
- [ ] All tests pass in CI
- [ ] Database migrations are reviewed
- [ ] Environment variables are documented
- [ ] Rollback procedure is documented
- [ ] Monitoring dashboards are configured
- [ ] Stakeholders are notified
- [ ] Git tag is created
- [ ] Release notes are published
