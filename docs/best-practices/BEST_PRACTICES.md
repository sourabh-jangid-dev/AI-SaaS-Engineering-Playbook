# ✅ BEST PRACTICES — Technology-Specific Standards

**Derived From:** LeadIQ-AI Production Audit  
**Purpose:** Technology-specific best practices for every tool in the AI SaaS stack

---

## Python

| Practice | Why | Priority |
|---|---|---|
| Use `pyproject.toml` over `requirements.txt` | Modern dependency management with lockfiles | High |
| Pin exact versions (`==`) in production | Prevents surprise breaking changes | Critical |
| Use type hints on all function signatures | Enables IDE support and static analysis | High |
| Use `pydantic` for data validation | Runtime type checking with clear error messages | High |
| Use virtual environments (`venv` or `poetry`) | Isolate project dependencies | Critical |
| Run `ruff` or `flake8` for linting | Catches bugs before runtime | Medium |
| Use `structlog` for structured logging | JSON logs are searchable and parseable | Medium |
| Never use `print()` for logging | Use `logging` module with appropriate levels | Medium |
| Handle exceptions explicitly — never bare `except:` | Bare except masks bugs | Critical |
| Use `pathlib.Path` over string manipulation for file paths | Cross-platform, safer, more readable | Low |

---

## FastAPI

| Practice | Why | Priority |
|---|---|---|
| Use `Pydantic` models for request/response validation | Automatic validation and OpenAPI docs | Critical |
| Use dependency injection for services | Testable, modular, clean | High |
| Use `BackgroundTasks` for non-blocking operations | Don't block the response | High |
| Return proper HTTP status codes (201, 400, 409, 500) | RESTful correctness | Critical |
| Use `HTTPException` with detail messages | Consistent error responses | High |
| Implement health check endpoint at `/health` | Required for monitoring and load balancers | Critical |
| Use middleware for CORS, logging, and rate limiting | Cross-cutting concerns centralized | High |
| Use `async def` for I/O-bound endpoints | Enables concurrent request handling | High |
| Set request body size limits | Prevents memory exhaustion attacks | Medium |
| Use `lifespan` events for startup/shutdown | Clean resource management | Medium |

---

## React / Next.js

| Practice | Why | Priority |
|---|---|---|
| Use TypeScript | Catches errors at compile time | Critical |
| Use server components by default (Next.js 14+) | Better performance, less client-side JS | High |
| Implement error boundaries | Prevent white screens of death | Critical |
| Use React Query / SWR for data fetching | Caching, deduplication, background refetching | High |
| Never store secrets in client-side code | Bundle is publicly accessible | Critical |
| Use environment variables with `NEXT_PUBLIC_` prefix for client vars | Next.js convention for public vs server vars | High |
| Implement loading states and skeleton screens | User experience during data fetching | Medium |
| Use semantic HTML | Accessibility and SEO | Medium |
| Implement proper SEO metadata | Title, description, og tags per page | Medium |

---

## Supabase

| Practice | Why | Priority |
|---|---|---|
| Use RPC functions for business logic | Keeps logic in the database, prevents race conditions | Critical |
| Never expose `service_role` key to clients | Full admin access — use `anon` key for client-side | Critical |
| Use Row Level Security (RLS) | Defense-in-depth access control | Critical |
| Use `SECURITY DEFINER` with `SET search_path` | Prevents search path injection attacks | High |
| Revoke direct table access from public roles | Force all access through versioned RPC functions | High |
| Use `advisory locks` for concurrency control | Prevents race conditions on contested resources | High |
| Version your RPC functions (`_v1`, `_v2`) | Backward-compatible API evolution | High |
| Use `pgTAP` for database testing | SQL-level test assertions | Medium |
| Monitor connection pool usage | Supabase has connection limits | Medium |
| Use `timestamptz` over `timestamp` | Always store timezone-aware timestamps | High |

---

## PostgreSQL

| Practice | Why | Priority |
|---|---|---|
| Always use `CREATE INDEX CONCURRENTLY` in production | Avoids table locks during index creation | Critical |
| Use `CHECK` constraints for enum-like fields | Database-level validation | High |
| Use `gen_random_uuid()` for UUID primary keys | Native, performant UUID generation | Medium |
| Use `jsonb` over `json` | Supports indexing and efficient querying | High |
| Implement `updated_at` triggers | Automatic timestamp maintenance | Medium |
| Use `EXPLAIN ANALYZE` before deploying new queries | Understand query performance | High |
| Partition large tables by date | Maintains query performance as data grows | Medium |
| Use `pg_stat_statements` for query monitoring | Identifies slow queries | Medium |

---

## Docker / Docker Compose

| Practice | Why | Priority |
|---|---|---|
| Use specific image tags, not `latest` | Reproducible builds | Critical |
| Use multi-stage builds | Smaller production images | High |
| Never run containers as root | Security hardening | High |
| Use health checks in Compose | Enables dependency ordering and monitoring | High |
| Use `.env` files for configuration | Separates secrets from code | Critical |
| Use named volumes for persistent data | Data survives container recreation | High |
| Set resource limits (memory, CPU) | Prevents runaway containers | Medium |
| Use `docker compose down -v` carefully | `-v` deletes named volumes (data loss) | Critical |
| Log to stdout/stderr | Let Docker handle log aggregation | Medium |
| Use `restart: unless-stopped` | Auto-restart on failure | Medium |

---

## n8n

| Practice | Why | Priority |
|---|---|---|
| Store workflow JSON in version control | Track changes, enable rollback | Critical |
| Use environment variables for all config | Don't hardcode URLs, keys, or thresholds | Critical |
| Set `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` | Required for Code nodes to read `$env` | High |
| Use HTTP Request nodes over native integration nodes when flexibility matters | More control, fewer black-box behaviors | Medium |
| Test nodes individually before connecting | Isolate failures | High |
| Use `Continue on Fail` strategically | Some failures should not block the pipeline | Medium |
| Export workflow JSON after every significant change | Version control backup | High |
| Use semantic node names | Readability in the workflow canvas | Medium |
| Don't put business logic in n8n expressions | Use Code nodes for complex logic | High |
| Version your workflow files | `workflow-v1.0.json`, `workflow-v1.1.json` | High |

---

## Git / GitHub

| Practice | Why | Priority |
|---|---|---|
| Use feature branches | Isolate work, enable code review | Critical |
| Use Conventional Commits | Automated changelogs, semantic versioning | High |
| Use pull requests for all changes | Code review, documentation, audit trail | Critical |
| Use branch protection rules | Prevent force pushes to main | Critical |
| Tag releases with semantic versioning | Clear release history | High |
| Use `.github/ISSUE_TEMPLATE/` | Standardize bug reports and feature requests | Medium |
| Use `git-secrets` or `gitleaks` pre-commit hook | Prevent accidental secret commits | Critical |
| Write meaningful commit messages | Future you will thank present you | High |
| Squash merge feature branches | Clean main branch history | Medium |
| Delete branches after merge | Keep branch list clean | Low |

---

## AI Agents / RAG

| Practice | Why | Priority |
|---|---|---|
| Always validate AI output programmatically | LLMs produce unexpected output formats | Critical |
| Implement fallback models | If GPT-4 fails, try GPT-3.5 or Claude | High |
| Log all prompts and responses | Debugging, cost tracking, quality improvement | Critical |
| Use structured output (JSON mode) when available | Reduces parsing failures | High |
| Implement retry with exponential backoff | Transient API errors are common | High |
| Track token usage per request | Cost monitoring and optimization | High |
| Use low temperature for deterministic tasks | Reduces output variance | High |
| Implement prompt versioning | A/B testing, rollback, quality tracking | High |
| Never trust LLM output for security decisions | LLMs can be manipulated via prompt injection | Critical |
| Cache LLM responses for identical inputs | Reduces costs and latency | Medium |

---

## REST APIs

| Practice | Why | Priority |
|---|---|---|
| Always return consistent response envelopes | Client parsing reliability | High |
| Always include correlation/request IDs | Distributed tracing | High |
| Always paginate list endpoints | Prevent memory exhaustion | High |
| Always validate input at the API boundary | Defense in depth | Critical |
| Never expose internal error details in production | Security | Critical |
| Document all endpoints with OpenAPI/Swagger | Developer experience | High |
| Use ISO 8601 for all timestamps | Universal format, timezone-aware | High |
| Use HTTPS only | Data in transit encryption | Critical |
| Implement rate limiting | Prevent abuse | High |
| Return `429 Too Many Requests` with `Retry-After` header | Standard rate limit response | Medium |

---

## Environment Variables / Secrets

| Practice | Why | Priority |
|---|---|---|
| Use `.env.example` with placeholder values | Document required config without exposing secrets | Critical |
| Never commit `.env` files | Contains real secrets | Critical |
| Use different keys per environment | Limit blast radius of compromised keys | Critical |
| Rotate secrets on a schedule (90 days) | Limit exposure window | High |
| Use a secrets manager in production (Vault, AWS SSM) | Centralized, audited secret access | High |
| Validate all required env vars at startup | Fail fast with clear error messages | High |
| Prefix public vars with `PUBLIC_` or `NEXT_PUBLIC_` | Convention separates public from private | Medium |
| Use `UPPER_SNAKE_CASE` for env var names | Convention | Low |

---

## Authentication / Authorization

| Practice | Why | Priority |
|---|---|---|
| Use JWT with short expiry (15 min) + refresh tokens | Balance security with UX | High |
| Hash passwords with `bcrypt` or `argon2` | Slow hashing prevents brute force | Critical |
| Implement RBAC (role-based access control) | Granular permissions | High |
| Use HTTPS-only cookies for session tokens | Prevent XSS token theft | Critical |
| Implement CSRF protection | Prevent cross-site request forgery | High |
| Rate limit login attempts | Prevent brute force attacks | Critical |
| Log all authentication events | Audit trail for security incidents | High |
| Implement webhook signature verification | Prevent unauthorized webhook calls | Critical |

---

## Error Handling

| Practice | Why | Priority |
|---|---|---|
| Use structured error responses | `{ "error": { "code": "...", "message": "...", "details": [] } }` | High |
| Log errors with full context (correlation ID, input data) | Debugging efficiency | Critical |
| Implement global error handlers | Catch unhandled exceptions | Critical |
| Distinguish client errors (4xx) from server errors (5xx) | Correct HTTP semantics | High |
| Never swallow exceptions silently | `catch (e) {}` is a bug factory | Critical |
| Implement circuit breakers for external services | Prevent cascade failures | High |
| Return actionable error messages in development | Speed up debugging | Medium |
| Return generic error messages in production | Prevent information leakage | High |

---

## Monitoring / Logging

| Practice | Why | Priority |
|---|---|---|
| Use structured JSON logs | Machine-parseable, searchable | High |
| Include correlation ID in every log entry | Distributed tracing | Critical |
| Log at appropriate levels (debug, info, warn, error) | Filter noise in production | High |
| Monitor application-level metrics (latency, error rate, throughput) | System health visibility | Critical |
| Set up alerts for critical thresholds | Proactive incident detection | Critical |
| Use centralized log aggregation (ELK, Loki, CloudWatch) | Searchable across services | High |
| Monitor third-party API usage and costs | Cost control | High |
| Implement health check endpoints | Load balancer and monitoring integration | Critical |
