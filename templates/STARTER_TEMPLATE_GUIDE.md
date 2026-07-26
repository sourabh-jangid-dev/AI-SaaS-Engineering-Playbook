# 🚀 STARTER TEMPLATE GUIDE — Perfect AI SaaS Project Template

**Purpose:** Blueprint for initializing any future AI SaaS project in under 1 hour.

---

## 1. Folder Structure

```
ai-saas-template/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml                    # Test on every push
│   │   ├── cd.yml                    # Deploy on merge to main
│   │   └── security.yml              # Secret scanning
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   └── PULL_REQUEST_TEMPLATE.md
├── src/
│   ├── api/
│   │   ├── routes/                   # API endpoint handlers
│   │   ├── middleware/               # Auth, logging, rate limiting
│   │   └── schemas/                  # Request/response Pydantic models
│   ├── services/
│   │   ├── ai_service.py             # LLM client with fallback and caching
│   │   ├── notification_service.py   # Slack, email, webhook dispatch
│   │   └── reservation_service.py    # Deduplication and idempotency
│   ├── integrations/
│   │   ├── gemini.py                 # Gemini API client
│   │   ├── slack.py                  # Slack API client
│   │   ├── gmail.py                  # Gmail API client
│   │   └── sheets.py                 # Google Sheets client
│   ├── prompts/
│   │   ├── v1/                       # Versioned prompt directory
│   │   │   ├── system.md             # System prompt
│   │   │   └── user_template.md      # User prompt template
│   │   └── README.md                 # Prompt engineering guidelines
│   ├── models/
│   │   ├── lead.py                   # Domain models
│   │   └── enums.py                  # Shared enums
│   ├── config/
│   │   ├── settings.py               # Pydantic Settings class
│   │   └── constants.py              # Application constants
│   └── utils/
│       ├── logging.py                # Structured logging setup
│       ├── ids.py                    # ID generation utilities
│       └── normalization.py          # Data normalization utilities
├── tests/
│   ├── unit/
│   │   ├── test_ai_service.py
│   │   ├── test_validation.py
│   │   └── test_normalization.py
│   ├── integration/
│   │   ├── test_api.py
│   │   └── test_database.py
│   ├── fixtures/
│   │   ├── test_leads.json
│   │   └── expected_outputs.json
│   └── conftest.py                   # Shared test fixtures
├── migrations/
│   ├── 001_initial_schema.sql
│   └── 002_rpc_functions.sql
├── n8n/
│   ├── workflows/
│   │   └── pipeline-v1.0.json        # Canonical workflow
│   └── README.md
├── docs/
│   ├── architecture/
│   │   ├── overview.md
│   │   └── decisions/                # ADR files
│   ├── api/
│   │   └── openapi.yaml
│   ├── runbooks/
│   │   ├── deployment.md
│   │   ├── incident_response.md
│   │   └── rollback.md
│   └── setup.md
├── scripts/
│   ├── setup.sh                      # One-command dev environment setup
│   ├── seed.py                       # Database seeding
│   └── generate_test_data.py         # Test data generator
├── deploy/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── docker-compose.override.yml.example
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml           # Pre-commit hooks (gitleaks, linting)
├── Makefile                          # Common commands
├── pyproject.toml                    # Python project config + dependencies
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
└── LICENSE
```

---

## 2. Makefile (Common Commands)

```makefile
.PHONY: setup dev test lint clean deploy

setup:           ## Initial project setup
	cp .env.example .env
	docker volume create app_data
	docker compose up -d
	supabase start
	supabase db reset

dev:             ## Start development environment
	docker compose up -d
	uvicorn src.api.main:app --reload --port 8000

test:            ## Run all tests
	pytest tests/ -v --cov=src --cov-report=term-missing

lint:            ## Run linters
	ruff check src/ tests/
	ruff format src/ tests/ --check

clean:           ## Clean up development environment
	docker compose down
	supabase stop

deploy:          ## Deploy to production
	docker compose -f deploy/docker-compose.yml up -d
```

---

## 3. GitHub Actions CI

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -e ".[dev]"
      - run: ruff check src/ tests/
      - run: pytest tests/ -v --cov=src

  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: gitleaks/gitleaks-action@v2
```

---

## 4. Pre-commit Configuration

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.18.0
    hooks:
      - id: gitleaks
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.4.0
    hooks:
      - id: ruff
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
```

---

## 5. Environment Variables Template

```bash
# .env.example — Copy to .env and fill in real values
# NEVER commit .env to version control

# Application
APP_ENV=development                    # development | staging | production
APP_PORT=8000
APP_SECRET_KEY=CHANGE_ME_GENERATE_A_RANDOM_STRING

# Database (Supabase)
SUPABASE_URL=http://host.docker.internal:54321
SUPABASE_ANON_KEY=YOUR_ANON_KEY
SUPABASE_SERVICE_ROLE_KEY=YOUR_SERVICE_ROLE_KEY

# AI (Google Gemini)
LLM_API_KEY=YOUR_GEMINI_API_KEY
LLM_MODEL=gemini-2.5-flash
LLM_TIMEOUT_MS=30000
LLM_FALLBACK_MODEL=gemini-2.0-flash    # Fallback if primary fails

# Integrations
SLACK_BOT_TOKEN=YOUR_SLACK_BOT_TOKEN
SLACK_CHANNEL_HOT=#sales-hot
GMAIL_SENDER_EMAIL=team@company.com
GOOGLE_SHEETS_SPREADSHEET_ID=YOUR_SPREADSHEET_ID

# Monitoring
LOG_LEVEL=info                         # debug | info | warn | error
SENTRY_DSN=                            # Optional: Sentry error tracking

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000
```

---

## 6. README Template

```markdown
# Project Name

Brief description (1-2 sentences).

## Quick Start

\`\`\`bash
git clone <repo-url>
cd <project>
make setup    # One-command setup
make dev      # Start development
make test     # Run tests
\`\`\`

## Architecture

[Link to architecture doc]

## API Documentation

[Link to OpenAPI spec or API docs]

## Development

### Prerequisites
- Docker Desktop
- Python 3.11+
- Supabase CLI

### Environment Setup
1. Copy `.env.example` to `.env`
2. Fill in API keys
3. Run `make setup`

## Deployment

[Link to deployment runbook]

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md)

## License

MIT
```

---

## 7. Docker Compose Template

```yaml
services:
  app:
    build:
      context: .
      dockerfile: deploy/Dockerfile
    ports:
      - "${APP_PORT:-8000}:8000"
    environment:
      - APP_ENV=${APP_ENV:-development}
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_SERVICE_ROLE_KEY=${SUPABASE_SERVICE_ROLE_KEY}
      - LLM_API_KEY=${LLM_API_KEY}
      - LLM_MODEL=${LLM_MODEL}
    volumes:
      - app_data:/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  n8n:
    image: n8nio/n8n:1.50.0           # Pinned version, not :latest
    ports:
      - "5678:5678"
    environment:
      - N8N_BLOCK_ENV_ACCESS_IN_NODE=false
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_SERVICE_ROLE_KEY=${SUPABASE_SERVICE_ROLE_KEY}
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

volumes:
  app_data:
  n8n_data:
  redis_data:
```

---

## 8. Setup Checklist for New Project

- [ ] Clone template repository
- [ ] Rename project in `pyproject.toml`, `README.md`, `docker-compose.yml`
- [ ] Install pre-commit hooks: `pre-commit install`
- [ ] Set up `.env` from `.env.example`
- [ ] Create GitHub repository with branch protection
- [ ] Configure CI/CD in `.github/workflows/`
- [ ] Set up Supabase project (local or cloud)
- [ ] Create initial database migration
- [ ] Configure third-party API credentials
- [ ] Write first test
- [ ] Make first commit
- [ ] Verify CI passes

**Estimated setup time:** 45–60 minutes  
**Time saved per project:** 8–16 hours of boilerplate setup
