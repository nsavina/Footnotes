.PHONY: lint lint-fix help install dev test test-unit test-integration test-db db db-down migrate migration docker-build docker-run clean
TEST_DATABASE_URL = postgresql+asyncpg://footnotes:footnotes@localhost:5433/footnotes_test

help: ## Show available commands
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-14s %s\n", $$1, $$2}'

install: ## Create .venv and install dependencies
	uv sync

dev: ## Run the API with auto-reload on http://localhost:8000
	uv run uvicorn footnotes.app:app --reload

test: ## Run all tests (needs: make db, make test-db)
	DATABASE_URL=$(TEST_DATABASE_URL) uv run pytest

test-unit: ## Run unit tests (no database needed)
	uv run pytest tests/unit

test-integration: ## Run integration tests (needs: make db, make test-db)
	DATABASE_URL=$(TEST_DATABASE_URL) uv run pytest tests/integration

test-db: ## Create the test database (if missing) and apply migrations
	docker compose exec db createdb -U footnotes footnotes_test || true
	DATABASE_URL=$(TEST_DATABASE_URL) uv run alembic upgrade head

storage: ## Create the storage bucket (if missing) and make it publicly readable
	uv run python scripts/init_storage.py

db: ## Start PostgreSQL and S3 in Docker (in the background)
	docker compose up -d --wait db s3

db-down: ## Stop Docker containers (database data is kept)
	docker compose down

migrate: ## Apply database migrations
	uv run alembic upgrade head

migration: ## Create a migration from model changes: make migration m="add users"
	uv run alembic revision --autogenerate -m "$(m)"

docker-build: ## Build the Docker image
	docker build --target runtime -t footnotes .

docker-run: ## Run API + PostgreSQL in Docker on http://localhost:8000
	docker compose up --build

docker-test: ## Run all tests in containers; the stack is removed afterwards
	@docker compose -f compose.test.yaml run --rm --build tests; \
	status=$$?; \
	docker compose -f compose.test.yaml down; \
	exit $$status

clean: ## Remove .venv and caches
	rm -rf .venv .pytest_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

lint: ## Check formatting and lint rules (no changes)
	uv run ruff format --check .
	uv run ruff check .
	uv run mypy

lint-fix: ## Format code and apply safe lint fixes
	uv run ruff format .
	uv run ruff check --fix .
	uv run mypy
