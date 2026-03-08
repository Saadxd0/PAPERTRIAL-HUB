.PHONY: help bootstrap up down dev dev-down logs seed backup health test lint build

COMPOSE      = docker compose
COMPOSE_DEV  = docker compose -f docker-compose.yml -f docker-compose.dev.yml

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

# ── Setup ───────────────────────────────────────────────────────────────────
bootstrap: ## First-time setup (env files, build images)
	bash scripts/bootstrap.sh

# ── Production-like local stack ─────────────────────────────────────────────
up: ## Start full stack (production Dockerfiles)
	bash scripts/dev-up.sh

down: ## Stop all services
	bash scripts/dev-down.sh

down-v: ## Stop and remove all volumes (WARNING: deletes data)
	bash scripts/dev-down.sh --volumes

# ── Development stack (hot reload) ──────────────────────────────────────────
dev: ## Start with hot reload (backend + frontend live edits)
	$(COMPOSE_DEV) up -d
	@echo ""
	@echo "  Dev stack running:"
	@echo "  App:      http://localhost"
	@echo "  API docs: http://localhost/api/docs"
	@echo "  Grafana:  http://localhost:3001"

dev-down: ## Stop dev stack
	$(COMPOSE_DEV) down --remove-orphans

# ── Data ────────────────────────────────────────────────────────────────────
seed: ## Seed demo users and data
	bash scripts/seed-data.sh

backup: ## Backup PostgreSQL database
	bash scripts/backup-db.sh

# ── Observability ────────────────────────────────────────────────────────────
health: ## Check all service health
	bash scripts/check-health.sh

logs: ## Tail all logs
	$(COMPOSE) logs -f

logs-backend: ## Tail backend logs
	$(COMPOSE) logs -f backend

logs-worker: ## Tail worker logs
	$(COMPOSE) logs -f worker

# ── Testing ─────────────────────────────────────────────────────────────────
test: ## Run backend tests
	$(COMPOSE) exec backend pytest tests/ -v

test-local: ## Run backend tests locally (no Docker)
	cd apps/backend && pytest tests/ -v

lint: ## Run backend linting
	cd apps/backend && black --check . && isort --check-only . && flake8 app

lint-fix: ## Auto-fix backend formatting
	cd apps/backend && black . && isort .

# ── Build ────────────────────────────────────────────────────────────────────
build: ## Build all Docker images
	$(COMPOSE) build --parallel

build-backend: ## Build backend image only
	$(COMPOSE) build backend

build-frontend: ## Build frontend image only
	$(COMPOSE) build frontend

# ── Database ─────────────────────────────────────────────────────────────────
migrate: ## Run Alembic migrations
	$(COMPOSE) exec backend alembic upgrade head

migration: ## Create new migration (usage: make migration MSG="add table")
	$(COMPOSE) exec backend alembic revision --autogenerate -m "$(MSG)"

psql: ## Open PostgreSQL shell
	$(COMPOSE) exec postgres psql -U docuflow

redis-cli: ## Open Redis shell
	$(COMPOSE) exec redis redis-cli
