# 🚀 AI SaaS Starter Project Template

Production-ready boilerplate starter repository for new AI SaaS projects based on the **AI SaaS Engineering Playbook**.

---

## ⚡ Quick Start (Setup in 5 Minutes)

```bash
# 1. Initialize environment configuration
copy .env.example .env

# 2. Install pre-commit secret scanning & linters
pip install pre-commit && pre-commit install

# 3. Start local database & containers
make setup

# 4. Start local development server
make dev
```

---

## 📁 Repository Blueprint

```text
.
├── .env.example              # Environment variable contract (NO secrets)
├── .gitignore                # Production ignore rules
├── .pre-commit-config.yaml   # Pre-commit secret scanning (gitleaks) & formatting
├── docker-compose.yml        # Local development container orchestration
├── Makefile                  # Standard developer commands
├── pyproject.toml            # Dependencies and tool configurations
├── src/
│   ├── __init__.py
│   └── main.py               # Production FastAPI entry point
└── migrations/
    └── 001_initial_schema.sql # Database schema migration
```

---

## 🛠️ Developer Commands

Run `make help` to view all available commands:
- `make setup` — Initialize local containers & environment
- `make dev` — Run API server with hot reload
- `make test` — Execute unit & integration tests
- `make lint` — Run linters & code formatters
- `make clean` — Wipe temporary caches
