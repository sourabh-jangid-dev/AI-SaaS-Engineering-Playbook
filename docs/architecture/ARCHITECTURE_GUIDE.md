# 🏛️ ARCHITECTURE GUIDE — Ideal AI SaaS Reference Architecture

**Purpose:** Define the ideal architecture for future AI SaaS projects based on lessons from LeadIQ-AI.

---

## 1. Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
│  Web App (Next.js) │ Mobile App │ API Clients │ Webhooks        │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                      INGRESS LAYER                               │
│  API Gateway / Load Balancer                                     │
│  • Rate limiting          • SSL termination                      │
│  • Authentication         • Request routing                      │
│  • Input validation       • CORS handling                        │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER                              │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  FastAPI      │  │  n8n         │  │  Background Workers  │  │
│  │  REST API     │  │  Workflows   │  │  (Celery/BullMQ)     │  │
│  │              │  │              │  │                      │  │
│  │  • Routes    │  │  • Pipelines │  │  • Async processing  │  │
│  │  • Handlers  │  │  • Triggers  │  │  • Retries           │  │
│  │  • Middleware│  │  • Routing   │  │  • Scheduled tasks   │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬───────────┘  │
│         │                 │                      │              │
└─────────┼─────────────────┼──────────────────────┼──────────────┘
          │                 │                      │
          ▼                 ▼                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AI LAYER                                    │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  LLM Router  │  │  Prompt      │  │  RAG Engine          │  │
│  │              │  │  Manager     │  │                      │  │
│  │  • Primary   │  │              │  │  • Vector store      │  │
│  │  • Fallback  │  │  • Templates │  │  • Embeddings        │  │
│  │  • Cache     │  │  • Versions  │  │  • Context retrieval │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│                                                                  │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                  │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  PostgreSQL   │  │  Redis       │  │  Object Storage      │  │
│  │  (Supabase)   │  │  Cache/Queue │  │  (S3/GCS)            │  │
│  │              │  │              │  │                      │  │
│  │  • State     │  │  • Cache     │  │  • Files             │  │
│  │  • RPCs      │  │  • Sessions  │  │  • Logs              │  │
│  │  • Events    │  │  • Pub/Sub   │  │  • Backups           │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│                                                                  │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                   INTEGRATION LAYER                              │
│                                                                  │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌──────────┐    │
│  │ Slack  │ │ Gmail  │ │ CRM    │ │ Sheets │ │ Webhooks │    │
│  └────────┘ └────────┘ └────────┘ └────────┘ └──────────┘    │
│                                                                  │
│  Each integration has: retry logic, status tracking,            │
│  independent failure isolation, and audit logging               │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                  OBSERVABILITY LAYER                             │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  Structured   │  │  Metrics     │  │  Alerting            │  │
│  │  Logging      │  │  Dashboard   │  │                      │  │
│  │  (JSON)       │  │  (Grafana)   │  │  • PagerDuty/Slack   │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Why Each Layer Exists

### Ingress Layer
**Why:** Centralizes cross-cutting concerns (auth, rate limiting, validation) so application code doesn't need to implement them.  
**LeadIQ lesson:** The webhook had no authentication or rate limiting. In production, this is a security vulnerability and cost risk.  
**Technology:** Nginx, Traefik, AWS ALB, or Cloudflare Workers.

### Application Layer
**Why:** Separates business logic from infrastructure.  
**LeadIQ lesson:** All business logic was embedded in n8n Code nodes, making it untestable outside n8n. A FastAPI service alongside n8n would allow independent testing and scaling.  
**Technology:** FastAPI (Python) or Express (Node.js) for API; n8n for visual workflow automation; Celery/BullMQ for background processing.

### AI Layer
**Why:** Isolates AI concerns (prompt management, model routing, caching) from business logic.  
**LeadIQ lesson:** The LLM call was a direct HTTP request with no caching, no fallback, and no model routing. A dedicated AI layer prevents these issues.  
**Technology:** Custom LLM Router service, LangChain/LlamaIndex for RAG, Pinecone/pgvector for vector storage.

### Data Layer
**Why:** Provides durable state management with ACID guarantees.  
**LeadIQ lesson:** The Supabase RPC architecture was excellent. Adding Redis for caching and queuing would reduce database load and enable async processing.  
**Technology:** Supabase PostgreSQL for state, Redis for cache/queue, S3/GCS for file storage.

### Integration Layer
**Why:** Isolates third-party service interactions with independent retry and failure handling.  
**LeadIQ lesson:** The `mark_integration_status_v1` function correctly tracks each integration's status independently. This pattern should be standard.  
**Technology:** Custom integration clients with retry, circuit breaker, and status tracking.

### Observability Layer
**Why:** You can't fix what you can't see.  
**LeadIQ lesson:** TEST_RESULTS.md says "Execution Latency: Not measured." No monitoring was implemented.  
**Technology:** Structured logging (Pino/structlog), Grafana dashboards, PagerDuty/Slack alerting.

---

## 3. Data Flow Patterns

### Synchronous Request-Response (Current LeadIQ Pattern)

```
Client → API → AI → Database → Integrations → Response
```
**Pros:** Simple, immediate feedback  
**Cons:** Client waits for all processing; slow; fragile under load  
**Use when:** Response time < 3 seconds; low throughput (<100 RPM)

### Async Queue-Based (Recommended for Scale)

```
Client → API → Queue → Response (202 Accepted)
                 ↓
              Worker → AI → Database → Integrations
                 ↓
              Webhook callback or polling endpoint
```
**Pros:** Client doesn't wait; independent scaling; resilient to spikes  
**Cons:** More complex; requires status polling or callback  
**Use when:** Processing time > 3 seconds; throughput > 100 RPM

### Event-Driven (Recommended for Complex Workflows)

```
Client → API → Event Bus → Multiple Consumers
                              ↓         ↓        ↓
                           AI Scorer  Logger  Notifier
```
**Pros:** Decoupled; each consumer scales independently; easy to add new consumers  
**Cons:** Eventually consistent; harder to debug  
**Use when:** Multiple downstream actions; complex routing; audit requirements

---

## 4. Key Architecture Decisions for AI SaaS

| Decision | Recommendation | Tradeoff |
|---|---|---|
| Sync vs Async | Async for AI calls | Complexity ↑, Resilience ↑ |
| Monolith vs Services | Start monolith, extract services at pain points | Simplicity ↑ early, Scaling flexibility ↓ early |
| SQL vs NoSQL | PostgreSQL (via Supabase) for structured data | Schema rigidity ↑, Query power ↑, Consistency ↑ |
| n8n vs Custom Code | n8n for integrations, custom code for core logic | Debuggability ↑ (n8n), Testability ↑ (custom) |
| Caching strategy | Redis for LLM response caching | Memory cost ↑, API cost ↓, Latency ↓ |
| Model strategy | Primary + Fallback + Cache | Complexity ↑, Reliability ↑, Cost ↓ |

---

## 5. Deployment Architecture

### Local Development
```
Docker Compose:
  - App service (FastAPI or n8n)
  - Supabase (PostgreSQL + Studio)
  - Redis (cache + queue)
```

### Staging / Production
```
Cloud Provider:
  - Container service (ECS, Cloud Run, or Fly.io)
  - Managed PostgreSQL (Supabase Cloud or RDS)
  - Managed Redis (Upstash or ElastiCache)
  - CDN for static assets (Cloudflare or CloudFront)
  - Log aggregation (CloudWatch or Loki)
  - Monitoring (Grafana Cloud or Datadog)
```

---

## 6. Scaling Strategy

| Stage | Throughput | Architecture | Infrastructure |
|---|---|---|---|
| MVP | < 100 leads/day | Single instance, sync | Docker Compose on VPS |
| Growth | 100–1,000/day | Queue-based, 2 workers | Managed containers |
| Scale | 1,000–10,000/day | Event-driven, autoscaling | Kubernetes or serverless |
| Enterprise | 10,000+/day | Multi-region, multi-tenant | Full cloud-native |
