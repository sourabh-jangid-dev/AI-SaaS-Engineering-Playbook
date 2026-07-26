# 🗺️ ROADMAP FOR NEXT PROJECT — Strategic Project Planning Guide

**Purpose:** Strategic roadmap that applies all lessons from LeadIQ-AI to the next project.

---

## 1. Next Project Readiness Assessment

Before starting any new project, answer these questions:

| Question | LeadIQ Answer | Next Project Target |
|---|---|---|
| Is the problem clearly defined? | ✅ Yes (PRD existed) | Must be finalized (not draft) |
| Is the tech stack validated? | ✅ Yes | Must be tested before committing |
| Is CI/CD configured? | ❌ No | Must exist before first code commit |
| Are secrets protected by tooling? | ❌ No (pre-commit hooks missing) | gitleaks installed on day 1 |
| Is the database schema designed? | ✅ Yes (excellent) | Must include migration tests |
| Are API contracts documented? | ⚠️ Partially | OpenAPI spec required |
| Is monitoring planned? | ❌ No | Metrics from day 1 |
| Are all credentials tested? | ❌ No (Sheets crashed) | All credentials tested before build |

---

## 2. Phased Development Approach

### Phase 0: Foundation (Week 0 — 2 days)

**Before ANY code is written:**

```
Day 1:
├── [ ] Create GitHub repo with branch protection
├── [ ] Install pre-commit hooks (gitleaks, linting)
├── [ ] Configure CI/CD pipeline (GitHub Actions)
├── [ ] Create .env.example and .gitignore
├── [ ] Set up Docker Compose for local development
├── [ ] Write README with setup instructions
└── [ ] Create project Makefile

Day 2:
├── [ ] Write Problem Statement (1 page)
├── [ ] Write User Stories with acceptance criteria
├── [ ] Draw Architecture Diagram
├── [ ] Write Architecture Decision Records (ADRs)
├── [ ] Design Database Schema (ERD + migrations)
├── [ ] Define API Contracts (OpenAPI)
└── [ ] Create milestone schedule
```

**Why this order:** LeadIQ had excellent documentation but no CI/CD. Foundation first eliminates the "I'll add it later" trap.

**Deliverables:** Repository with CI/CD, design docs, and skeleton code.  
**Time budget:** 16 hours

---

### Phase 1: Core Pipeline (Weeks 1–2)

**Build the minimum viable processing pipeline:**

```
Week 1:
├── [ ] Database migrations (schema + RPC functions)
├── [ ] Database tests (pgTAP — all RPCs tested)
├── [ ] API server with health check endpoint
├── [ ] Input validation middleware
├── [ ] Data normalization service
├── [ ] Reservation/deduplication service (port from LeadIQ)
└── [ ] Unit tests for all above

Week 2:
├── [ ] LLM client with fallback and caching (port from LeadIQ)
├── [ ] LLM output parser and validator (port from LeadIQ)
├── [ ] Prompt management (versioned files)
├── [ ] Integration test: full pipeline (webhook → DB → LLM → DB)
├── [ ] Load test: 50 concurrent requests
└── [ ] Performance baseline measurement
```

**Why this order:** Core logic first, integrations later. LeadIQ spent 25% of its commits debugging Google Sheets integration. Core pipeline should work without any integrations.

**Deliverables:** Working pipeline that accepts, scores, and stores leads.  
**Time budget:** 40 hours

---

### Phase 2: Integrations (Weeks 3–4)

**Add external service integrations one at a time:**

```
Week 3:
├── [ ] Slack notification service (with retry and status tracking)
├── [ ] Gmail service (with AI-generated email content)
├── [ ] Google Sheets logging service
├── [ ] Each integration tested independently with real credentials
└── [ ] Integration failure isolation verified

Week 4:
├── [ ] CRM integration (GoHighLevel or equivalent)
├── [ ] Webhook callback for async status updates
├── [ ] Admin dashboard or monitoring endpoint
├── [ ] End-to-end test with all integrations
└── [ ] Performance test with integrations
```

**Why this order:** Each integration is added independently and tested in isolation. LeadIQ's integration failures cascaded because they were added simultaneously.

**Deliverables:** Full pipeline with all integrations working and independently failure-isolated.  
**Time budget:** 40 hours

---

### Phase 3: Production Readiness (Week 5)

**Harden for production:**

```
├── [ ] Security review (authentication, rate limiting, input sanitization)
├── [ ] Monitoring dashboards configured
├── [ ] Alerting rules configured
├── [ ] Operational runbooks written (incident response, rollback, scaling)
├── [ ] Load test at 2x expected peak
├── [ ] Staging deployment and validation
├── [ ] Production deployment checklist completed
├── [ ] Demo recorded
└── [ ] Documentation finalized (remove all "Draft" statuses)
```

**Why this phase exists:** LeadIQ shipped without monitoring, alerting, or runbooks. This phase ensures operational readiness.

**Deliverables:** Production-ready system with monitoring and documentation.  
**Time budget:** 20 hours

---

## 3. Time Budget Comparison

| Activity | LeadIQ-AI (Estimated) | Next Project (Target) | Savings |
|---|---|---|---|
| Planning & Design | 10 hours | 16 hours (+60%) | +6 hours invested |
| Core Development | 20 hours | 20 hours | Same |
| Integration Debugging | 15 hours | 5 hours | -10 hours saved |
| Migration/Tooling Overhead | 10 hours | 0 hours | -10 hours saved |
| Google Sheets Debugging | 8 hours | 1 hour | -7 hours saved |
| Secret Management Fixes | 2 hours | 0 hours | -2 hours saved |
| Documentation | 20 hours | 10 hours | -10 hours saved |
| CI/CD Setup | 0 hours | 4 hours | +4 hours invested |
| Monitoring | 0 hours | 4 hours | +4 hours invested |
| **Total** | **~85 hours** | **~60 hours** | **~29% faster** |

**Key insight:** Investing 10 more hours in planning saves 39 hours of debugging and rework.

---

## 4. Technology Stack Recommendations

### Carry Forward from LeadIQ (Proven)

| Technology | Use Case | Why Keep |
|---|---|---|
| Supabase (PostgreSQL) | Database + RPC functions | Excellent RPC pattern, advisory locks, pgTAP |
| Docker Compose | Local development | Reproducible environments |
| n8n | Visual workflow orchestration | Good for non-developer workflow management |
| Gemini Flash | LLM scoring/classification | Fast, cheap, good enough |
| Google Sheets | Human-readable logging | Simple audit trail for business users |

### Add for Next Project

| Technology | Use Case | Why Add |
|---|---|---|
| FastAPI | API server | Testable, performant, OpenAPI auto-docs |
| Redis | Caching + queuing | LLM response caching, async job queue |
| GitHub Actions | CI/CD | Automated testing and deployment |
| gitleaks | Secret scanning | Pre-commit + CI secret prevention |
| Pydantic | Data validation | Type-safe validation with clear errors |
| pytest | Testing framework | Industry standard, fixtures, coverage |
| Grafana | Monitoring | Dashboards and alerting |

### Consider Replacing

| Current | Replacement | When | Why |
|---|---|---|---|
| n8n Code nodes for logic | FastAPI services | When > 10 Code nodes | Testability, debuggability |
| Google Sheets for logging | Database views + admin dashboard | When > 1,000 leads/month | Scalability, queryability |
| Manual deployment | Docker + CI/CD | Always | Reproducibility, speed |

---

## 5. Reusable Component Integration Plan

Components to port from LeadIQ-AI into the next project:

| Component | Source | Porting Effort | Priority |
|---|---|---|---|
| Reservation/dedup system | `supabase/migrations/` | 4 hours (generalize) | P0 |
| LLM output parser | `n8n/v1/node_06_parse_llm_json.js` | 2 hours (port to Python) | P0 |
| Input validator | `n8n/v1/node_02_validate_lead.js` | 1 hour (port to Pydantic) | P0 |
| Docker Compose template | `docker-compose.yml` | 30 minutes | P0 |
| Database test patterns | `supabase/tests/` | 1 hour | P1 |
| Lead scoring prompt | `prompts/lead_scoring.md` | 30 minutes | P1 |

---

## 6. Risk Mitigation Plan

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| LLM API outage | Medium | High | Fallback model + circuit breaker |
| Database connection exhaustion | Low | High | Connection pooling + monitoring |
| Secret exposure | Low | Critical | Pre-commit hooks + CI scanning |
| Scope creep | High | Medium | Written scope + milestone gates |
| Integration failures | Medium | Medium | Independent testing + failure isolation |
| Performance degradation | Medium | Medium | Async processing + caching |

---

## 7. Success Criteria

### The next project is successful if:

| Criteria | Measurement | Target |
|---|---|---|
| Development time | Start to production | ≤ 5 weeks |
| Bug density | Bugs per 100 LOC | < 2 |
| Test coverage | Line coverage | > 80% |
| CI/CD reliability | Green builds | > 95% |
| Response time | p95 latency | < 3 seconds (sync) or < 200ms (async) |
| Error rate | Failed requests | < 1% |
| Security findings | Critical vulnerabilities | 0 |
| Documentation | All sections complete | 100% (no "Draft" status) |
| Cost efficiency | LLM cost per lead | < $0.005 |
| Reuse ratio | Code reused from LeadIQ | > 30% |

---

## 8. 30-60-90 Day Plan

### Day 30: Foundation + Core
- [ ] Repository with CI/CD is live
- [ ] Database schema and RPCs are deployed and tested
- [ ] Core pipeline processes leads end-to-end
- [ ] All unit and integration tests pass
- [ ] Performance baseline is documented

### Day 60: Integration + Hardening
- [ ] All integrations working with failure isolation
- [ ] Monitoring dashboards active
- [ ] Security review completed
- [ ] Load tested at 2x expected peak
- [ ] Staging environment deployed

### Day 90: Production + Optimization
- [ ] Production deployed with monitoring
- [ ] Runbooks and documentation finalized
- [ ] Performance optimized (caching, async processing)
- [ ] Team trained on operations
- [ ] Retrospective completed and lessons documented

---

## 9. One-Page Quick Start

```
WEEK 0: FOUNDATION
  → Repo + CI/CD + Pre-commit hooks + Design docs
  
WEEK 1-2: CORE PIPELINE
  → DB → Validation → Normalization → Reservation → LLM → Tests
  
WEEK 3-4: INTEGRATIONS
  → Slack → Gmail → Sheets → CRM → Integration tests
  
WEEK 5: PRODUCTION
  → Security → Monitoring → Load test → Deploy → Document

TOTAL: 5 weeks, ~120 hours
SAVINGS vs LeadIQ: ~30% faster, 0 critical bugs, 0 secret leaks
```
