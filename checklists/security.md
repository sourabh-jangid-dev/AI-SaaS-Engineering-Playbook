# 🛡️ Security Audit Checklist

- [ ] **Secret Scanning:** `gitleaks` executed across full repository history (0 findings).
- [ ] **Environment Isolation:** No secrets committed to source control or container images.
- [ ] **Database Access Control:** Direct table access revoked; RLS enabled; RPC functions secured with `SECURITY DEFINER SET search_path = public, pg_temp`.
- [ ] **API Security:** All public endpoints rate limited; HMAC signature verification enabled on webhooks.
- [ ] **Prompt Injection Hardening:** User inputs sanitized prior to LLM prompt inclusion; output schemas strictly validated.
- [ ] **Container Hardening:** Containers run as non-root user (`USER appuser`).
