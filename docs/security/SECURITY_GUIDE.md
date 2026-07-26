# 🔒 SECURITY GUIDE — AI SaaS Security Standards

**Purpose:** Complete security guide for AI SaaS applications based on LeadIQ-AI audit findings.

---

## 1. Security Audit Findings (LeadIQ-AI)

| # | Finding | Severity | Status | Fix |
|---|---|---|---|---|
| SEC-001 | `.env` contains real Gemini API key | 🔴 Critical | Open | Rotate key immediately, install pre-commit hooks |
| SEC-002 | `.env` contains real Supabase service role key | 🔴 Critical | Open | Rotate key, use secrets manager |
| SEC-003 | No webhook authentication | 🟡 Medium | Open | Add HMAC signature verification |
| SEC-004 | No rate limiting on webhook endpoint | 🟡 Medium | Open | Add rate limiting middleware |
| SEC-005 | `SECURITY DEFINER` used without explicit `SET search_path` caveat | 🟢 Low | ✅ Mitigated | `SET search_path = public, pg_temp` is correctly set |
| SEC-006 | No prompt injection defense | 🟡 Medium | Open | Add input sanitization |
| SEC-007 | Internal error details exposed in dev mode | 🟢 Low | ✅ Handled | `APP_ENV` check in response builder |
| SEC-008 | Google Sheets as audit log | 🟡 Medium | Open | Sheets is not tamper-proof; use database events |
| SEC-009 | No CORS configuration | 🟡 Medium | Open | Configure CORS if frontend is added |
| SEC-010 | Supabase direct table access revoked | 🟢 Low | ✅ Done | Tables are accessed only through RPC functions |

---

## 2. Secrets Management

### Immediate Actions

```bash
# 1. Rotate the exposed Gemini API key
# Go to Google AI Studio → API Keys → Revoke old key → Generate new key

# 2. Rotate Supabase keys
# If using local dev: not critical (demo keys)
# If using Supabase Cloud: regenerate in dashboard

# 3. Install pre-commit secret scanning
pip install pre-commit
```

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.18.0
    hooks:
      - id: gitleaks
```

```bash
pre-commit install
```

### Secrets Hierarchy

```
Highest Security ──────────────────────── Lowest Security
│                                                      │
│  Production Secrets    Staging Secrets    Dev Secrets │
│  (Secrets Manager)     (Secrets Manager)  (.env file) │
│                                                      │
│  • AWS SSM             • AWS SSM          • .env     │
│  • HashiCorp Vault     • Vault            • local    │
│  • Google Secret Mgr   • GSM              • rotate   │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### Secret Rules

| Rule | Implementation |
|---|---|
| Never commit secrets to version control | Pre-commit hooks (gitleaks) |
| Use different keys per environment | Separate `.env` files or secrets manager |
| Rotate secrets every 90 days | Calendar reminders + rotation scripts |
| Audit secret access | Log when secrets are read |
| Minimize secret scope | API keys should have minimum required permissions |
| Use short-lived tokens | JWT with 15-minute expiry + refresh tokens |

---

## 3. API Security

### Authentication Standards

| Method | When to Use | Example |
|---|---|---|
| API Key (header) | Server-to-server, webhooks | `X-API-Key: sk-...` |
| Bearer Token (JWT) | User authentication | `Authorization: Bearer eyJ...` |
| HMAC Signature | Webhook verification | `X-Webhook-Signature: sha256=...` |
| OAuth2 | User-facing applications | Standard OAuth2 flow |

### Webhook Signature Verification

```python
import hmac
import hashlib

def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
    """Verify webhook payload using HMAC-SHA256."""
    expected = hmac.new(
        secret.encode('utf-8'),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(f"sha256={expected}", signature)

# Usage in FastAPI:
@app.post("/webhook/leads")
async def receive_webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("X-Webhook-Signature", "")
    
    if not verify_webhook_signature(body, signature, WEBHOOK_SECRET):
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    # Process webhook...
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/webhook/leads")
@limiter.limit("60/minute")
@limiter.limit("1000/hour")
async def receive_webhook(request: Request):
    # Process...
```

### Input Validation

```python
from pydantic import BaseModel, Field, validator
import re

class LeadInput(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    email: str = Field(min_length=5, max_length=254)
    company: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1, max_length=5000)
    phone: str | None = Field(None, max_length=20)
    country: str | None = Field(None, max_length=100)
    source: str | None = Field(None, max_length=50)
    
    @validator('email')
    def validate_email(cls, v):
        pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]{2,}$'
        if not re.match(pattern, v.strip()):
            raise ValueError('Invalid email format')
        return v.strip().lower()
    
    @validator('message')
    def sanitize_message(cls, v):
        # Remove potential prompt injection patterns
        return sanitize_for_llm(v)
```

---

## 4. Database Security

### Access Control Pattern (From LeadIQ — Correct)

```sql
-- 1. Revoke all direct table access
REVOKE ALL ON TABLE public.leads FROM public, anon, authenticated, service_role;

-- 2. Grant access only through versioned RPC functions
GRANT EXECUTE ON FUNCTION public.reserve_lead_v1(...) TO service_role;
GRANT EXECUTE ON FUNCTION public.complete_lead_v1(...) TO service_role;

-- 3. Use SECURITY DEFINER with explicit search_path
CREATE OR REPLACE FUNCTION public.reserve_lead_v1(...)
RETURNS TABLE (...)
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public, pg_temp  -- Prevents search_path injection
AS $$
BEGIN
  -- Function body
END;
$$;
```

### Row Level Security (RLS)

```sql
-- Enable RLS on all tables
ALTER TABLE public.leads ENABLE ROW LEVEL SECURITY;

-- Policy: Only service_role can access leads
CREATE POLICY "Service role full access" ON public.leads
  FOR ALL
  TO service_role
  USING (true);

-- Policy: Authenticated users can read their own leads (if multi-tenant)
CREATE POLICY "Users read own leads" ON public.leads
  FOR SELECT
  TO authenticated
  USING (organization_id = auth.jwt() ->> 'org_id');
```

---

## 5. LLM Security

### Prompt Injection Defense

| Layer | Defense | Implementation |
|---|---|---|
| Input | Sanitize user input | Remove injection patterns |
| Prompt | Use system prompt for instructions | Separate system and user messages |
| Output | Validate output schema | Pydantic validation |
| Logic | Never use LLM for auth decisions | Keep security logic deterministic |

### Input Sanitization

```python
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?(above|previous)",
    r"you\s+are\s+now",
    r"new\s+instructions:",
    r"system\s*:",
    r"act\s+as",
    r"pretend\s+to\s+be",
    r"do\s+not\s+follow",
    r"override",
]

def sanitize_for_llm(text: str, max_length: int = 5000) -> str:
    sanitized = text[:max_length]
    for pattern in INJECTION_PATTERNS:
        sanitized = re.sub(pattern, "[FILTERED]", sanitized, flags=re.IGNORECASE)
    return sanitized
```

---

## 6. Infrastructure Security

### Docker Security Checklist

- [ ] Pin image versions (never use `latest`)
- [ ] Run containers as non-root user
- [ ] Set resource limits (CPU, memory)
- [ ] Don't expose unnecessary ports
- [ ] Use read-only file systems where possible
- [ ] Scan images for vulnerabilities (`docker scout`)
- [ ] Don't store secrets in images

### Network Security

- [ ] Use HTTPS for all external communication
- [ ] Use internal networks for service-to-service communication
- [ ] Don't expose database ports publicly
- [ ] Use firewall rules to restrict access
- [ ] Enable network policies in Kubernetes (if applicable)

### Environment Hardening

```yaml
# docker-compose.yml security additions
services:
  app:
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

---

## 7. Security Monitoring

### What to Monitor

| Event | Alert Level | Action |
|---|---|---|
| Failed authentication attempts (>10/min) | Critical | Block IP, investigate |
| Unusual API usage patterns | Warning | Review, potentially rate limit |
| New API key created | Info | Confirm with team |
| RPC function errors (permission denied) | Warning | Check for unauthorized access |
| LLM output validation failures (>10%) | Warning | Check for prompt injection |
| Secret rotation overdue (>90 days) | Warning | Rotate immediately |

### Security Logging

```python
# Log security-relevant events
security_logger.info("authentication_success", extra={
    "user_id": user.id,
    "ip": request.client.host,
    "user_agent": request.headers.get("user-agent"),
    "correlation_id": correlation_id,
})

security_logger.warning("authentication_failure", extra={
    "ip": request.client.host,
    "reason": "invalid_api_key",
    "key_prefix": api_key[:8] + "...",  # Log prefix only, never full key
    "correlation_id": correlation_id,
})
```

---

## 8. Incident Response Plan

### Severity Levels

| Level | Definition | Response Time | Example |
|---|---|---|---|
| P0 (Critical) | Data breach, key exposure | < 15 minutes | API key committed to public repo |
| P1 (High) | Service down, security vulnerability | < 1 hour | Unauthenticated endpoint exploited |
| P2 (Medium) | Degraded security, suspicious activity | < 4 hours | Unusual rate of failed auth attempts |
| P3 (Low) | Policy violation, minor misconfiguration | < 24 hours | Expired SSL certificate on staging |

### Response Steps (P0 — Key Exposure)

1. **Contain** (0–15 min): Revoke the exposed key immediately
2. **Assess** (15–60 min): Determine what access the key provided and audit access logs
3. **Remediate** (1–4 hrs): Generate new keys, update all consumers, verify no unauthorized access
4. **Review** (1–2 days): Root cause analysis, add prevention measures
5. **Communicate** (as needed): Notify affected parties if data was accessed

---

## 9. Security Checklist for New Projects

### Day 1 (Before any code)
- [ ] Install pre-commit secret scanning hooks
- [ ] Create `.env.example` with placeholder values
- [ ] Add `.env` to `.gitignore`
- [ ] Set up branch protection on main

### Before First Deploy
- [ ] All endpoints have authentication
- [ ] Rate limiting is configured
- [ ] Input validation is comprehensive
- [ ] Database access is through RPC functions only
- [ ] RLS is enabled on all tables
- [ ] HTTPS is configured
- [ ] No secrets in code or Docker images
- [ ] Health check endpoint is non-authenticated but returns no sensitive data

### Monthly Review
- [ ] Rotate API keys and secrets
- [ ] Review access logs for anomalies
- [ ] Update dependencies for security patches
- [ ] Scan container images for vulnerabilities
- [ ] Review and update security policies
