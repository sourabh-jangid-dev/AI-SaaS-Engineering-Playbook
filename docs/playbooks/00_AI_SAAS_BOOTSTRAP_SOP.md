# 🏗️ AI SaaS BOOTSTRAP SOP — Standard Operating Procedure

**Document Type:** Master Bootstrap Guide & Standard Operating Procedure  
**Version:** 1.0.0  
**Status:** Living Document  
**Derived From:** LeadIQ-AI Production Audit (15-document engineering suite)  
**Purpose:** This is the EXACT step-by-step procedure for starting every future AI SaaS project. Follow it in order. Do not skip steps.

> **Core Principle:** Every hour invested in planning saves 4–6 hours of rework. LeadIQ-AI proved this — 25% of commits were debugging issues that proper planning would have prevented entirely.

---

## TABLE OF CONTENTS

```
PHASE 0 — PLANNING & DECISION MAKING ............... Steps 01–08  (Day 1–2)
PHASE 1 — REPOSITORY & INFRASTRUCTURE .............. Steps 09–16  (Day 3)
PHASE 2 — DATABASE & DATA LAYER .................... Steps 17–22  (Day 4–5)
PHASE 3 — BACKEND & API LAYER ...................... Steps 23–31  (Day 6–8)
PHASE 4 — AI / LLM LAYER .......................... Steps 32–39  (Day 9–10)
PHASE 5 — INTEGRATIONS ............................. Steps 40–46  (Day 11–13)
PHASE 6 — FRONTEND (if applicable) ................. Steps 47–53  (Day 14–16)
PHASE 7 — WORKFLOWS & ORCHESTRATION ................ Steps 54–58  (Day 17–18)
PHASE 8 — TESTING & QUALITY ........................ Steps 59–66  (Day 19–21)
PHASE 9 — DEPLOYMENT & OPERATIONS .................. Steps 67–75  (Day 22–24)
PHASE 10 — DOCUMENTATION & PORTFOLIO ............... Steps 76–85  (Day 25–27)
PHASE 11 — LAUNCH & POST-LAUNCH .................... Steps 86–92  (Day 28–30)
```

**Total Duration:** 30 calendar days (≈ 120–160 working hours)

---

# PHASE 0 — PLANNING & DECISION MAKING

> **Time Budget:** 16 hours (Days 1–2)  
> **Rule:** NO code is written during this phase. Not a single line.  
> **LeadIQ Lesson:** The project had excellent docs but they were written DURING development, causing drift. Write them BEFORE.

---

### Step 01: Write the Problem Statement

**Time:** 2 hours  
**Output:** `docs/PROBLEM_STATEMENT.md`

Write exactly one page answering:

```markdown
# Problem Statement

## What problem are we solving?
[2–3 sentences describing the pain point]

## Who has this problem?
[Target user persona with specific details]

## How are they solving it today?
[Current workaround or competitor solution]

## What does success look like?
[Measurable outcomes — not features]

## What are we NOT building?
[Explicit exclusions to prevent scope creep]
```

**Why this is first:** LeadIQ-AI's PRD was `Status: Draft` and never finalized. A problem statement forces clarity before you fall in love with your solution.

**Checkpoint:** ☐ Can you explain the problem in one sentence to a non-technical person?

---

### Step 02: Write User Stories with Acceptance Criteria

**Time:** 3 hours  
**Output:** `docs/USER_STORIES.md`

For each feature, write:

```markdown
### US-001: [Story Title]
**As a** [user type]
**I want** [action]
**So that** [value/outcome]

**Acceptance Criteria:**
- [ ] Given [context], when [action], then [result]
- [ ] Given [error case], when [action], then [error handling]
- [ ] Performance: [response time, throughput requirement]
```

**Priority classification:**
- **P0 (Must Have):** System doesn't work without it
- **P1 (Should Have):** Core user value, but not launch-blocking
- **P2 (Nice to Have):** Enhancement, defer to v2

**LeadIQ Lesson:** The email reply prompt was scoped as M2 but a placeholder was committed. If it's not P0, don't create files for it yet.

**Checkpoint:** ☐ Every P0 story has at least 2 acceptance criteria (happy path + error path)?

---

### Step 03: Choose the Technology Stack

**Time:** 2 hours  
**Output:** `docs/decisions/ADR-001-technology-stack.md`

For every major technology choice, fill in this template:

```markdown
## ADR-001: Technology Stack

### Decision
| Layer | Technology | Version | Why |
|---|---|---|---|
| API Server | FastAPI | 0.111+ | Auto OpenAPI docs, async, Pydantic validation |
| Database | Supabase (PostgreSQL 15) | Latest | RPC functions, advisory locks, pgTAP, free tier |
| AI/LLM | Google Gemini Flash | 2.5 | Fast, cheap, structured output support |
| Orchestration | n8n | 1.50+ | Visual workflows, webhook triggers |
| Cache/Queue | Redis | 7+ | LLM response caching, async job queue |
| Frontend | Next.js | 14+ | SSR, file-based routing, React ecosystem |
| Deployment | Docker Compose → Cloud Run | Latest | Local parity, easy cloud migration |
| CI/CD | GitHub Actions | N/A | Free for public repos, integrated |

### Alternatives Considered
| Rejected | Why |
|---|---|
| Express.js | No built-in validation, no auto API docs |
| MongoDB | No ACID transactions, no advisory locks |
| OpenAI GPT | Higher cost, similar quality for classification |
| AWS Lambda | Cold start latency, vendor lock-in |

### Risks
| Risk | Mitigation |
|---|---|
| Supabase outage | Database can be self-hosted PostgreSQL |
| Gemini API changes | LLM client abstraction allows model swap |
| n8n version breaking changes | Pin n8n version, test before upgrading |
```

**LeadIQ Lesson:** The tech stack choices were actually good (n8n, Supabase, Gemini). The mistake was not testing n8n node behaviors before committing configurations.

**Checkpoint:** ☐ Every technology has a documented "why" AND a "what if it fails" plan?

---

### Step 04: Design the System Architecture

**Time:** 3 hours  
**Output:** `docs/architecture/ARCHITECTURE.md`

Draw all three diagrams:

**Diagram 1 — System Context (boxes and arrows):**
```
                    ┌─────────────┐
                    │  End Users  │
                    └──────┬──────┘
                           │ HTTPS
                           ▼
┌──────────────────────────────────────────────┐
│              YOUR SYSTEM                      │
│                                              │
│  ┌─────────┐  ┌─────────┐  ┌──────────────┐│
│  │ API     │  │ Workers │  │ Admin Panel  ││
│  │ Server  │  │         │  │ (optional)   ││
│  └────┬────┘  └────┬────┘  └──────────────┘│
│       │            │                        │
│       ▼            ▼                        │
│  ┌──────────────────────┐                   │
│  │  PostgreSQL + Redis  │                   │
│  └──────────────────────┘                   │
└──────────────────────────────────────────────┘
         │              │             │
         ▼              ▼             ▼
    ┌─────────┐   ┌──────────┐  ┌─────────┐
    │ Gemini  │   │  Slack   │  │  Gmail  │
    │ API     │   │  API     │  │  API    │
    └─────────┘   └──────────┘  └─────────┘
```

**Diagram 2 — Data Flow (how a single request moves through the system):**
```
Request → Validate → Normalize → Deduplicate → Score (LLM) → Route → Notify → Respond
```

**Diagram 3 — State Machine (for your core entity):**
```
received → processing → qualified → completed
                ↓                        ↓
              failed              needs_recovery
```

**LeadIQ Lesson:** The architecture documentation was excellent. The state machine for reservations was production-grade. Replicate this quality.

**Checkpoint:** ☐ Can a new developer understand the system from these three diagrams alone?

---

### Step 05: Design the Database Schema

**Time:** 3 hours  
**Output:** `docs/architecture/DATABASE.md` + `migrations/001_initial_schema.sql`

1. Draw the Entity-Relationship Diagram
2. Define every table with columns, types, and constraints
3. Define every state machine with legal transitions
4. Define every RPC function signature (input/output)
5. Plan indexes for every anticipated query pattern
6. Write the first migration file

```sql
-- migrations/001_initial_schema.sql
-- Rule: This file must be runnable with `supabase db reset`

CREATE TABLE public.items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    -- ... columns with CHECK constraints ...
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

-- Rule: Every table gets an updated_at trigger
CREATE TRIGGER set_updated_at
    BEFORE UPDATE ON public.items
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();
```

**LeadIQ Lesson:** The database was the BEST component. The `reserve_lead_v1`/`complete_lead_v1` pattern with advisory locks and fencing tokens is production-grade. Port it directly.

**Checkpoint:** ☐ Every column has a type AND a constraint? ☐ Every status field has a documented state machine?

---

### Step 06: Define the API Contract

**Time:** 2 hours  
**Output:** `docs/api/API.md` or `docs/api/openapi.yaml`

Define every endpoint:

```markdown
### POST /api/v1/leads

**Authentication:** API Key (X-API-Key header)
**Rate Limit:** 60/minute, 1000/hour

**Request Body:**
| Field | Type | Required | Validation |
|---|---|---|---|
| name | string | Yes | 1–200 characters |
| email | string | Yes | Valid email format |
| company | string | Yes | 1–200 characters |
| message | string | Yes | 1–5000 characters |

**Success Response (201):**
```json
{
  "data": { "lead_id": "LEAD-xxx", "status": "processing" },
  "meta": { "correlation_id": "CORR-xxx", "timestamp": "..." }
}
```

**Error Response (400):**
```json
{
  "error": { "code": "VALIDATION_ERROR", "message": "...", "details": [...] },
  "meta": { "correlation_id": "CORR-xxx" }
}
```
```

**LeadIQ Lesson:** The webhook had no authentication and no rate limiting. Define these BEFORE building.

**Checkpoint:** ☐ Every endpoint has request schema, success response, AND error response documented?

---

### Step 07: Define the AI Contract

**Time:** 2 hours  
**Output:** `src/prompts/v1/system.md` + `src/prompts/v1/user_template.md` + `src/prompts/v1/test_fixtures.json`

```markdown
# AI Contract v1.0

## System Prompt
[Full system prompt — stored as a file, not inline in code]

## User Template
[Template with {{placeholders}} for runtime data]

## Output Schema
{"field": "type and constraints"}

## Validation Rules
- field1: must be one of [A, B, C]
- field2: integer 0–100
- field3: string, 10–200 characters

## Priority Reconciliation
- If score >= 80: priority must be "HOT"
- If score >= 50 and < 80: priority must be "WARM"
- If score < 50: priority must be "COLD"
- Code is authoritative over LLM output

## Test Fixtures
[Minimum 10 test cases covering every category and edge case]
```

**LeadIQ Lesson:** The AI contract was excellent documentation but the implementation diverged from it. Write the contract first, then implement it EXACTLY. Add a CI test that validates conformance.

**Checkpoint:** ☐ Contract has system prompt, user template, output schema, validation rules, AND test fixtures?

---

### Step 08: Create the Milestone Schedule

**Time:** 1 hour  
**Output:** `docs/MILESTONES.md`

```markdown
# Milestone Schedule

## M0: Foundation (Days 1–3)
- Repo, CI/CD, Docker, design docs
- **Gate:** CI pipeline passes, Docker Compose starts, all docs reviewed

## M1: Core Pipeline (Days 4–10)
- Database, API server, LLM integration
- **Gate:** End-to-end test passes (webhook → DB → LLM → DB → response)

## M2: Integrations (Days 11–16)
- Slack, Gmail, Sheets, CRM
- **Gate:** Each integration tested independently with real credentials

## M3: Quality & Security (Days 17–24)
- Testing suite, security hardening, performance optimization
- **Gate:** >80% test coverage, 0 critical security findings, p95 < 3s

## M4: Launch & Portfolio (Days 25–30)
- Deployment, monitoring, documentation, portfolio materials
- **Gate:** Production deployed, monitoring active, demo recorded
```

**LeadIQ Lesson:** The project had no formal milestones. Development drifted — v1.0 through v1.3 happened organically rather than deliberately.

**Checkpoint:** ☐ Every milestone has a clear gate/exit criteria?

---

# PHASE 1 — REPOSITORY & INFRASTRUCTURE

> **Time Budget:** 8 hours (Day 3)  
> **Rule:** The FIRST commit includes CI/CD. No exceptions.  
> **LeadIQ Lesson:** All 16 commits were pushed directly to `main` with no CI/CD. Fix this on day 1.

---

### Step 09: Create the GitHub Repository

**Time:** 30 minutes

```bash
# Create repo on GitHub first (with README, .gitignore for your language, MIT license)
git clone git@github.com:your-org/project-name.git
cd project-name
```

Configure branch protection:
- ☐ Require pull request reviews before merging
- ☐ Require status checks to pass before merging
- ☐ Require branches to be up to date before merging
- ☐ Do not allow force pushes

---

### Step 10: Install Pre-Commit Hooks (BEFORE ANY CODE)

**Time:** 15 minutes

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.18.0
    hooks:
      - id: gitleaks

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.5.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-added-large-files
        args: ['--maxkb=500']
      - id: detect-private-key
```

```bash
pip install pre-commit
pre-commit install
pre-commit run --all-files  # Verify it works
```

**LeadIQ Lesson:** Real API keys were committed to `.env`. Pre-commit hooks would have blocked this.

**Checkpoint:** ☐ Running `git commit` now triggers gitleaks scanning?

---

### Step 11: Create the Folder Structure

**Time:** 30 minutes

```bash
# Create all directories at once
mkdir -p .github/workflows .github/ISSUE_TEMPLATE
mkdir -p src/api/routes src/api/middleware src/api/schemas
mkdir -p src/services src/integrations src/models src/config src/utils
mkdir -p src/prompts/v1
mkdir -p tests/unit tests/integration tests/fixtures
mkdir -p migrations
mkdir -p n8n/workflows
mkdir -p docs/architecture docs/api docs/runbooks docs/decisions
mkdir -p scripts
mkdir -p deploy
```

Create placeholder files so Git tracks the directories:

```bash
# .gitkeep in empty directories
find . -type d -empty -not -path './.git/*' -exec touch {}/.gitkeep \;
```

---

### Step 12: Create the .gitignore

**Time:** 10 minutes

```gitignore
# Environment and secrets
.env
.env.local
.env.*.local
*.pem
*.key

# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/
venv/

# Node
node_modules/
.next/
out/

# Docker
docker-compose.override.yml

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Debug/scratch
.debug/
.scratch/
*.log

# Test output
coverage/
htmlcov/
.pytest_cache/

# Supabase local
supabase/.temp/
```

---

### Step 13: Create the Environment Template

**Time:** 15 minutes

```bash
# .env.example — Copy to .env and fill in real values
# ⚠️  NEVER commit .env — only .env.example

# ─── Application ───────────────────────────────────
APP_ENV=development
APP_PORT=8000
APP_SECRET_KEY=CHANGE_ME_GENERATE_RANDOM_64_CHARS

# ─── Database (Supabase) ──────────────────────────
SUPABASE_URL=http://host.docker.internal:54321
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
DATABASE_URL=postgresql://postgres:postgres@localhost:54322/postgres

# ─── AI / LLM ─────────────────────────────────────
LLM_PROVIDER=gemini
LLM_API_KEY=your-gemini-api-key
LLM_MODEL=gemini-2.5-flash
LLM_FALLBACK_MODEL=gemini-2.0-flash
LLM_TIMEOUT_MS=30000
LLM_MAX_RETRIES=3
LLM_TEMPERATURE=0.1
LLM_MAX_OUTPUT_TOKENS=256

# ─── Integrations ─────────────────────────────────
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
SLACK_CHANNEL=channel-name
GMAIL_SENDER_EMAIL=team@company.com
GOOGLE_SHEETS_SPREADSHEET_ID=your-spreadsheet-id
GOOGLE_SHEETS_TAB_NAME=Sheet1

# ─── Monitoring ────────────────────────────────────
LOG_LEVEL=info
SENTRY_DSN=

# ─── Rate Limiting ─────────────────────────────────
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000

# ─── n8n (if using orchestration layer) ───────────
N8N_BLOCK_ENV_ACCESS_IN_NODE=false
```

---

### Step 14: Create the CI/CD Pipeline

**Time:** 1 hour

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install ruff
      - run: ruff check src/ tests/
      - run: ruff format src/ tests/ --check

  test:
    runs-on: ubuntu-latest
    needs: lint
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        ports: ['5432:5432']
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -e ".[dev]"
      - run: pytest tests/ -v --cov=src --cov-report=term-missing
        env:
          DATABASE_URL: postgresql://postgres:postgres@localhost:5432/postgres
          APP_ENV: test

  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

**LeadIQ Lesson:** Zero CI/CD existed. 4 consecutive fix commits (25% of total) would have been caught.

---

### Step 15: Set Up Docker Compose

**Time:** 1 hour

```yaml
# docker-compose.yml
services:
  app:
    build:
      context: .
      dockerfile: deploy/Dockerfile
    ports:
      - "${APP_PORT:-8000}:8000"
    env_file: .env
    depends_on:
      redis:
        condition: service_healthy
    volumes:
      - ./src:/app/src:ro       # Hot reload in dev
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 15s

  n8n:
    image: n8nio/n8n:1.50.0     # PINNED — never use :latest
    ports:
      - "5678:5678"
    env_file: .env
    environment:
      - N8N_BLOCK_ENV_ACCESS_IN_NODE=false
      - GENERIC_TIMEZONE=${TZ:-UTC}
    volumes:
      - n8n_data:/home/node/.n8n
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 3

volumes:
  n8n_data:
  redis_data:
```

```dockerfile
# deploy/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies first (cache layer)
COPY pyproject.toml .
RUN pip install --no-cache-dir -e .

# Copy application code
COPY src/ src/
COPY migrations/ migrations/

# Non-root user
RUN adduser --disabled-password --gecos '' appuser
USER appuser

EXPOSE 8000

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

### Step 16: Create the Makefile

**Time:** 15 minutes

```makefile
.PHONY: setup dev test lint clean deploy db-reset db-test

# ─── Development ───────────────────────────────────
setup:                   ## First-time project setup
	cp -n .env.example .env || true
	pip install pre-commit && pre-commit install
	pip install -e ".[dev]"
	docker compose up -d redis
	@echo "✅ Setup complete. Edit .env with your API keys."

dev:                     ## Start development environment
	docker compose up -d
	uvicorn src.api.main:app --reload --port 8000

stop:                    ## Stop all services
	docker compose down

# ─── Database ──────────────────────────────────────
db-reset:                ## Reset database (apply all migrations)
	supabase db reset

db-test:                 ## Run database tests
	supabase db test

# ─── Quality ───────────────────────────────────────
test:                    ## Run all tests
	pytest tests/ -v --cov=src --cov-report=term-missing

lint:                    ## Run linters
	ruff check src/ tests/
	ruff format src/ tests/ --check

format:                  ## Auto-format code
	ruff check src/ tests/ --fix
	ruff format src/ tests/

# ─── Deployment ────────────────────────────────────
build:                   ## Build production Docker image
	docker build -t $(PROJECT_NAME) -f deploy/Dockerfile .

deploy:                  ## Deploy to production
	docker compose -f deploy/docker-compose.prod.yml up -d

# ─── Utilities ─────────────────────────────────────
clean:                   ## Clean generated files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache htmlcov coverage.xml

seed:                    ## Seed database with test data
	python scripts/seed.py

help:                    ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

.DEFAULT_GOAL := help
```

### 🔒 PHASE 1 GATE CHECK

Before proceeding, verify:

- [ ] Repository exists on GitHub with branch protection
- [ ] Pre-commit hooks installed and passing (gitleaks verified)
- [ ] CI/CD pipeline runs on push (even if tests are placeholder)
- [ ] `docker compose up -d` starts all services
- [ ] `make help` shows all available commands
- [ ] `.env.example` exists; `.env` is gitignored
- [ ] Folder structure matches the plan

**First commit message:** `feat: initialize project with CI/CD, Docker, and pre-commit hooks`

---

# PHASE 2 — DATABASE & DATA LAYER

> **Time Budget:** 16 hours (Days 4–5)  
> **Rule:** Schema is designed, migrated, and tested BEFORE any API code is written.  
> **LeadIQ Lesson:** The database was the strongest component. Replicate this quality.

---

### Step 17: Initialize Supabase

**Time:** 30 minutes

```bash
supabase init                    # Creates supabase/ directory
supabase start                   # Starts local Supabase stack
supabase status                  # Get local keys and URLs
```

Update `.env` with local keys from `supabase status`.

---

### Step 18: Write Migration 001 — Schema

**Time:** 4 hours  
**Output:** `migrations/001_initial_schema.sql`

Follow these rules:
- Every table has `id UUID PRIMARY KEY DEFAULT gen_random_uuid()`
- Every table has `created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()`
- Every table has `updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()`
- Every text column has a `CHECK` constraint for valid values
- Every status column references a documented state machine
- Every foreign key has `ON DELETE` behavior specified
- Indexes are created for every column used in WHERE, JOIN, or ORDER BY

---

### Step 19: Write Migration 002 — RPC Functions

**Time:** 4 hours  
**Output:** `migrations/002_rpc_functions.sql`

Follow these rules:
- Every function is versioned: `function_name_v1`
- Every function uses `SECURITY DEFINER SET search_path = public, pg_temp`
- Every function validates its inputs with clear error messages
- Every mutation function uses advisory locks for concurrency control
- Every mutation is logged to an events table
- Direct table access is revoked; only RPC access is granted

**Port from LeadIQ:** The `reserve_lead_v1`, `complete_lead_v1`, and `mark_integration_status_v1` patterns.

---

### Step 20: Write Database Tests

**Time:** 3 hours  
**Output:** `supabase/tests/001_core_tests.sql`

Test every RPC function:
- Happy path (new item, update, completion)
- Duplicate detection (same identifier within window)
- Concurrency (two requests for same item)
- Invalid input rejection
- State transition enforcement
- Lease expiry and recovery

**Port from LeadIQ:** The pgTAP test pattern with 16 assertions.

---

### Step 21: Write Seed Data Script

**Time:** 1 hour  
**Output:** `scripts/seed.py`

```python
# Generate test data for development
# Categories: hot, warm, cold, edge cases
# Run with: python scripts/seed.py
```

---

### Step 22: Validate and Commit

**Time:** 30 minutes

```bash
supabase db reset        # Apply migrations
supabase db test         # Run pgTAP tests
git add migrations/ supabase/tests/
git commit -m "feat: add database schema, RPC functions, and pgTAP tests"
```

### 🔒 PHASE 2 GATE CHECK

- [ ] `supabase db reset` succeeds
- [ ] `supabase db test` — all tests pass
- [ ] Every RPC function is tested
- [ ] Every state transition is validated
- [ ] Seed data populates correctly

---

# PHASE 3 — BACKEND & API LAYER

> **Time Budget:** 24 hours (Days 6–8)  
> **Rule:** Every endpoint has input validation, error handling, and a test.  
> **LeadIQ Lesson:** Business logic lived in n8n Code nodes making it untestable. Put logic in the API server.

---

### Step 23: Initialize the Python Project

**Time:** 30 minutes

```toml
# pyproject.toml
[project]
name = "project-name"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.111.0",
    "uvicorn[standard]>=0.30.0",
    "pydantic>=2.7.0",
    "pydantic-settings>=2.3.0",
    "httpx>=0.27.0",
    "redis>=5.0.0",
    "structlog>=24.0.0",
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "pytest-cov>=5.0.0",
    "ruff>=0.5.0",
    "pre-commit>=3.7.0",
]
```

```bash
pip install -e ".[dev]"
```

---

### Step 24: Create the Configuration Module

**Time:** 30 minutes  
**Output:** `src/config/settings.py`

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_env: str = "development"
    app_port: int = 8000
    supabase_url: str
    supabase_service_role_key: str
    llm_api_key: str
    llm_model: str = "gemini-2.5-flash"
    llm_timeout_ms: int = 30000
    log_level: str = "info"
    rate_limit_per_minute: int = 60

    class Config:
        env_file = ".env"

settings = Settings()
```

**Rule:** All env vars must be validated at startup. If a required var is missing, the app crashes with a clear error.

---

### Step 25: Create the API Server Skeleton

**Time:** 1 hour  
**Output:** `src/api/main.py`

```python
from fastapi import FastAPI
from src.api.middleware.logging import LoggingMiddleware
from src.api.middleware.errors import global_error_handler
from src.api.routes import health, leads

app = FastAPI(title="Project Name", version="0.1.0")

app.add_middleware(LoggingMiddleware)
app.add_exception_handler(Exception, global_error_handler)

app.include_router(health.router)
app.include_router(leads.router, prefix="/api/v1")
```

---

### Step 26: Implement Health Check

**Time:** 15 minutes  
**Output:** `src/api/routes/health.py`

```python
@router.get("/health")
async def health_check():
    return {"status": "healthy", "version": "0.1.0", "timestamp": datetime.utcnow().isoformat()}
```

---

### Step 27: Implement Input Validation Schemas

**Time:** 1 hour  
**Output:** `src/api/schemas/lead.py`

Use Pydantic models for request/response validation.

---

### Step 28: Implement Core Business Logic Services

**Time:** 4 hours  
**Output:** `src/services/`

- `reservation_service.py` — Calls reservation RPCs
- `normalization_service.py` — Data normalization
- `routing_service.py` — Priority-based routing decisions

---

### Step 29: Implement API Routes

**Time:** 4 hours  
**Output:** `src/api/routes/leads.py`

Every route handler:
1. Validates input (Pydantic)
2. Calls service layer
3. Returns structured response
4. Handles errors with proper HTTP codes

---

### Step 30: Implement Middleware

**Time:** 2 hours  
**Output:** `src/api/middleware/`

- `logging.py` — Structured request/response logging with correlation IDs
- `errors.py` — Global error handler (generic messages in production)
- `rate_limit.py` — Rate limiting per IP

---

### Step 31: Write API Tests

**Time:** 4 hours  
**Output:** `tests/unit/test_*.py` + `tests/integration/test_api.py`

### 🔒 PHASE 3 GATE CHECK

- [ ] `make dev` starts the API server
- [ ] `curl http://localhost:8000/health` returns 200
- [ ] `make test` passes with >80% coverage
- [ ] All endpoints return proper error responses for invalid input
- [ ] Correlation IDs appear in all logs and responses

---

# PHASE 4 — AI / LLM LAYER

> **Time Budget:** 16 hours (Days 9–10)  
> **LeadIQ Lesson:** The LLM output parser was well-designed. The missing pieces: caching, fallback, and cost tracking.

---

### Step 32: Implement the LLM Client

**Output:** `src/services/ai_service.py`

Must include: primary model, fallback model, retry with backoff, timeout, response caching (Redis), token usage tracking.

### Step 33: Implement Prompt Management

**Output:** `src/prompts/v1/`

Load system prompt and user template from versioned files. Never hardcode prompts in code.

### Step 34: Implement Output Parser & Validator

**Output:** `src/services/llm_parser.py`

Handle: raw JSON, markdown-wrapped JSON, type coercion, schema validation, priority reconciliation.

### Step 35: Implement LLM Caching

**Output:** Redis-backed cache with configurable TTL.

### Step 36: Write Prompt Test Fixtures

**Output:** `src/prompts/v1/test_fixtures.json` — minimum 10 diverse test cases.

### Step 37–39: Test LLM Integration

Unit tests (mocked), integration tests (real API), fixture-based validation.

### 🔒 PHASE 4 GATE CHECK

- [ ] LLM client handles timeout, retry, and fallback
- [ ] Output parser handles raw JSON and markdown-wrapped JSON
- [ ] All 10+ test fixtures produce valid, schema-conformant output
- [ ] Cache hit/miss is logged
- [ ] Token usage is tracked per request

---

# PHASE 5 — INTEGRATIONS

> **Time Budget:** 24 hours (Days 11–13)  
> **Rule:** Each integration is built, tested, and verified INDEPENDENTLY.  
> **LeadIQ Lesson:** Google Sheets consumed 4 commits because it was configured without real credentials.

---

### Step 40: Set Up ALL Credentials FIRST

**Before writing any integration code:**

- [ ] Slack: Create app, add `chat:write` scope, install to workspace, invite to channel
- [ ] Gmail: Enable API, configure OAuth consent, create OAuth client, test authorization
- [ ] Google Sheets: Enable API, create spreadsheet, set headers, share with service account
- [ ] CRM: Create API key, test with curl

**LeadIQ Lesson:** The #1 integration debugging rule — test credentials BEFORE writing code.

### Steps 41–45: Implement Each Integration

Each integration service follows the same pattern:
1. Client with retry and timeout
2. Status tracking (`not_started → processing → completed/failed`)
3. Independent failure handling (one integration failing doesn't block others)
4. Unit test with mocked API + integration test with real credentials

### Step 46: End-to-End Integration Test

Test the full pipeline: webhook → validate → score → route → ALL integrations.

### 🔒 PHASE 5 GATE CHECK

- [ ] Each integration works independently with real credentials
- [ ] Failure of one integration does NOT block others
- [ ] Integration status is tracked in the database
- [ ] Retry logic works for transient failures

---

# PHASE 6 — FRONTEND (if applicable)

> **Time Budget:** 24 hours (Days 14–16)  
> **Skip this phase if the project is API-only / headless.**

### Steps 47–53: Standard Next.js setup

Initialize with `npx create-next-app@latest`, implement pages, connect to API, add auth.

---

# PHASE 7 — WORKFLOWS & ORCHESTRATION

> **Time Budget:** 16 hours (Days 17–18)  
> **LeadIQ Lesson:** Test every n8n node with real credentials in the editor BEFORE committing the JSON.

### Steps 54–58: n8n Workflow Setup

1. Import workflow JSON
2. Configure ALL credentials in n8n editor
3. Test each node individually
4. Test full workflow end-to-end
5. Export final JSON and commit

---

# PHASE 8 — TESTING & QUALITY

> **Time Budget:** 24 hours (Days 19–21)

### Steps 59–66: Test Suite Completion

| Test Type | Target Coverage | Tool |
|---|---|---|
| Unit tests | >80% line coverage | pytest |
| Integration tests | All API endpoints | pytest + httpx |
| Database tests | 100% of RPCs | pgTAP |
| AI fixture tests | 100% of test cases | Custom runner |
| Load test | 50 concurrent users | locust |
| Security scan | 0 critical findings | gitleaks + bandit |

### 🔒 PHASE 8 GATE CHECK

- [ ] `make test` passes with >80% coverage
- [ ] `supabase db test` passes all assertions
- [ ] Load test sustains 50 concurrent users without errors
- [ ] Security scan reports 0 critical findings

---

# PHASE 9 — DEPLOYMENT & OPERATIONS

> **Time Budget:** 24 hours (Days 22–24)  
> **LeadIQ Lesson:** Zero monitoring was implemented. TEST_RESULTS.md said "Not measured."

### Steps 67–75: Production Readiness

1. **Staging deployment** — Deploy to staging environment
2. **Monitoring dashboards** — Response time, error rate, LLM cost
3. **Alerting rules** — p95 > 3s, error rate > 1%, budget > 80%
4. **Operational runbooks** — Incident response, rollback, scaling
5. **Production deployment** — With approval gate
6. **Post-deployment verification** — Health check, smoke test
7. **Backup strategy** — Database backups, configuration backups

### 🔒 PHASE 9 GATE CHECK

- [ ] Staging deployment works
- [ ] Monitoring dashboards show real data
- [ ] Alerting fires on simulated failures
- [ ] Runbooks exist for: deployment, rollback, incident response
- [ ] Production health check returns 200

---

# PHASE 10 — DOCUMENTATION & PORTFOLIO

> **Time Budget:** 16 hours (Days 25–27)  
> **Rule:** No document has "Draft" status. Everything is finalized.  
> **LeadIQ Lesson:** Documentation was excellent but some docs were never finalized.

---

### Step 76: Finalize README

Must include: one-paragraph description, quick start (3 commands), architecture diagram, API reference link, contributing guide link.

### Step 77: Write API Documentation

OpenAPI spec auto-generated from FastAPI + supplementary markdown.

### Step 78: Write Operational Runbooks

```
docs/runbooks/
├── deployment.md          # Step-by-step deploy process
├── rollback.md            # How to roll back safely
├── incident_response.md   # What to do when things break
├── scaling.md             # How to handle increased load
└── monitoring.md          # What dashboards to check, when
```

### Step 79: Finalize Architecture Documentation

Verify all diagrams match the actual implementation.

### Step 80: Write CHANGELOG

Follow [Keep a Changelog](https://keepachangelog.com/) format. Every entry has a Git tag.

### Step 81: Create Portfolio README

A separate portfolio-optimized README (if project is for showcase):
- Problem → Solution → Architecture → Results → Tech Stack

### Step 82: Record Demo Video

30–60 second screen recording of the system in action.

### Step 83: Create Architecture Diagram (Visual)

Professional diagram for portfolio (Excalidraw, Mermaid, or draw.io).

### Step 84: Write Case Study

1-page case study: Problem, Approach, Technical Challenges, Results, Lessons.

### Step 85: Prepare Presentation Deck

5-slide deck: Problem, Solution, Demo, Architecture, Impact.

### 🔒 PHASE 10 GATE CHECK

- [ ] README has quick start that works in <5 minutes
- [ ] No document has "Draft" or "TODO" status
- [ ] Demo video is recorded and accessible
- [ ] All referenced files exist (no broken links)

---

# PHASE 11 — LAUNCH & POST-LAUNCH

> **Time Budget:** 8 hours (Days 28–30)

---

### Step 86: Final Security Review

- [ ] No secrets in code or configuration
- [ ] All endpoints authenticated
- [ ] Rate limiting active
- [ ] HTTPS only
- [ ] Input validation comprehensive

### Step 87: Production Launch

```bash
git tag -a v1.0.0 -m "Initial production release"
git push origin v1.0.0
make deploy
```

### Step 88: Post-Launch Monitoring (48 hours)

Watch dashboards for:
- Response time trending upward
- Error rate spikes
- LLM cost tracking
- Database connection usage

### Step 89: Retrospective

Write `docs/RETROSPECTIVE.md`:
- What went well
- What didn't go well
- What to do differently next time
- Time tracking comparison (planned vs actual)

### Step 90: Publish & Share

- [ ] GitHub repo is clean and public (if open-source)
- [ ] Portfolio site updated
- [ ] LinkedIn post drafted
- [ ] Demo link shared with stakeholders

### Step 91: Set Up Recurring Maintenance

- [ ] Weekly: Check monitoring dashboards
- [ ] Monthly: Rotate API keys, update dependencies
- [ ] Quarterly: Performance review, cost optimization

### Step 92: Archive Lessons Learned

Add lessons to the engineering playbook for the NEXT project.

---

# APPENDIX A — TIME TRACKING TEMPLATE

| Phase | Planned Hours | Actual Hours | Notes |
|---|---|---|---|
| Phase 0: Planning | 16 | | |
| Phase 1: Repository | 8 | | |
| Phase 2: Database | 16 | | |
| Phase 3: Backend | 24 | | |
| Phase 4: AI/LLM | 16 | | |
| Phase 5: Integrations | 24 | | |
| Phase 6: Frontend | 24 (or 0) | | |
| Phase 7: Workflows | 16 | | |
| Phase 8: Testing | 24 | | |
| Phase 9: Deployment | 24 | | |
| Phase 10: Docs/Portfolio | 16 | | |
| Phase 11: Launch | 8 | | |
| **Total** | **~160 hours** | | |

---

# APPENDIX B — QUICK REFERENCE CARD

```
Day 1–2:   PLAN     → Problem, Users, Tech Stack, Architecture, DB, API, AI Contract
Day 3:     SETUP    → Repo, CI/CD, Docker, Makefile, Pre-commit hooks
Day 4–5:   DATA     → Migrations, RPCs, pgTAP tests, Seed data
Day 6–8:   API      → FastAPI, Validation, Services, Routes, Middleware, Tests
Day 9–10:  AI       → LLM Client, Prompts, Parser, Caching, Fixtures
Day 11–13: CONNECT  → Slack, Gmail, Sheets, CRM (each tested independently)
Day 14–16: UI       → Frontend (if applicable)
Day 17–18: FLOW     → n8n workflows, orchestration
Day 19–21: QUALITY  → Full test suite, load test, security scan
Day 22–24: DEPLOY   → Staging, Monitoring, Alerting, Runbooks, Production
Day 25–27: DOCS     → README, API docs, Portfolio, Demo video, Case study
Day 28–30: LAUNCH   → Security review, Go-live, Monitor, Retrospective
```

**One rule to rule them all:**  
> *If it's not tested, it's not done. If it's not documented, it doesn't exist. If it's not monitored, it's not in production.*
