.PHONY: setup dev test lint clean help

setup:
	cp -n .env.example .env || true
	pip install pre-commit && pre-commit install
	pip install -e ".[dev]"
	docker compose up -d redis
	@echo "Setup completed successfully."

dev:
	docker compose up -d
	uvicorn src.main:app --reload --port 8000

test:
	pytest tests/ -v --cov=src

lint:
	ruff check src/ tests/
	ruff format src/ tests/ --check

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .coverage htmlcov

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'
