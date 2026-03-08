# Local Development Guide

## Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| Docker | 24+ | https://docs.docker.com/get-docker/ |
| Docker Compose | v2 | Included with Docker Desktop |
| Python | 3.12+ | https://python.org |
| Node.js | 20+ | https://nodejs.org |
| Git | Any | https://git-scm.com |

## First-Time Setup

```bash
# 1. Clone
git clone https://github.com/your-org/docuflow.git
cd docuflow

# 2. Bootstrap (creates .env files, builds images)
bash scripts/bootstrap.sh

# 3. Start everything
bash scripts/dev-up.sh

# 4. Seed demo users
bash scripts/seed-data.sh
```

## Individual Service Development

### Backend Only

```bash
cd apps/backend

# Create virtual environment
python -m venv .venv && source .venv/bin/activate

# Install dependencies
pip install -r requirements-dev.txt

# Start infrastructure
docker compose up postgres redis minio -d

# Run backend with hot reload
cp .env.example .env
# Edit .env: change host names from container names to localhost
uvicorn app.main:app --reload --port 8000

# API will be available at http://localhost:8000/api/docs
```

### Frontend Only

```bash
cd apps/frontend
npm install
cp .env.example .env.local
# Edit .env.local: point NEXT_PUBLIC_API_URL to local backend

npm run dev
# App at http://localhost:3000
```

### Worker Only

```bash
cd apps/backend
source .venv/bin/activate
celery -A app.worker.celery_app worker --loglevel=debug -Q metadata,notifications
```

## Running Tests

### Backend

```bash
cd apps/backend
pip install -r requirements-dev.txt aiosqlite

# All tests
pytest

# Specific test file
pytest tests/unit/test_workflow.py -v

# Coverage report
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

### Frontend

```bash
cd apps/frontend
npm test
npm run type-check
npm run lint
```

## Database Migrations

```bash
# Generate a new migration
cd apps/backend
alembic revision --autogenerate -m "add_my_table"

# Apply migrations
alembic upgrade head

# Rollback one
alembic downgrade -1
```

## Useful Commands

```bash
# View all logs
docker compose logs -f

# View specific service
docker compose logs -f backend

# Connect to DB
docker compose exec postgres psql -U docuflow

# Redis CLI
docker compose exec redis redis-cli

# MinIO CLI
docker compose exec minio mc alias set local http://localhost:9000 minioadmin minioadmin123
docker compose exec minio mc ls local/docuflow-documents

# Celery worker status
docker compose exec worker celery -A app.worker.celery_app inspect active

# Health check all services
bash scripts/check-health.sh
```

## Environment Variables

See `apps/backend/.env.example` and `apps/frontend/.env.example` for all variables.

Key ones to change for local dev:

```env
# Backend
SECRET_KEY=your-dev-key       # Must be set
DATABASE_URL=...              # Change host to localhost if running outside Docker
DEBUG=true                    # Enable SQL logging
```

## Troubleshooting

**Port conflicts**: Check `docker compose ps` and stop conflicting services.

**MinIO bucket not found**: Run `bash scripts/dev-up.sh` — bucket auto-creation happens on first upload.

**Backend import errors**: Ensure you're running in the backend venv with `source .venv/bin/activate`.

**Celery tasks not running**: Verify Redis is running and `CELERY_BROKER_URL` is correct.
