# DocuFlow — Internal Document Processing & Approval Platform

> A production-ready, portfolio-grade internal business platform for document upload, metadata extraction, approval workflows, audit logging, in-app notifications, and full-stack observability.

[![CI Pipeline](https://github.com/your-org/docuflow/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/docuflow/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Next.js](https://img.shields.io/badge/Next.js-15-black)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED)
![Kubernetes](https://img.shields.io/badge/Kubernetes-ready-326CE5)

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Frontend](#frontend)
- [Docker](#docker)
- [Kubernetes](#kubernetes)
- [CI/CD Pipeline](#cicd-pipeline)
- [Monitoring](#monitoring--observability)
- [Security](#security)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Future Improvements](#future-improvements)

---

## Overview

DocuFlow manages the full document lifecycle inside an organization:

| Step | What happens |
|------|-------------|
| **Upload** | Employee uploads PDF/DOCX/image with title, type, priority, tags |
| **Process** | Celery worker extracts metadata in the background |
| **Route** | Document assigned to reviewer and approver |
| **Review** | Reviewer adds internal notes, moves to "Under Review" |
| **Approve/Reject** | Approver makes the final decision with reason |
| **Audit** | Every action logged immutably — who, what, when, IP |
| **Notify** | In-app notifications sent on every status change |

### Roles

| Role | Capabilities |
|------|-------------|
| **Employee** | Upload, submit, view own documents |
| **Reviewer** | Review documents, add internal notes |
| **Approver** | Approve or reject documents |
| **Admin** | Full access, user management, status overrides, audit logs |

---

## Architecture

```
┌────────────────────────────────────────────────────────────┐
│                    Browser (Next.js 15)                    │
│  Login · Register · Dashboard · Documents · Notifications  │
└───────────────────────────┬────────────────────────────────┘
                            │ HTTP :80
                    ┌───────▼────────┐
                    │     Nginx      │  Rate limiting · Security headers
                    └───┬───────┬────┘
              /api/*    │       │  /*
     ┌─────────────────▼┐     ┌▼──────────────────┐
     │  FastAPI Backend  │     │  Next.js Frontend  │
     │  :8000            │     │  :3000             │
     └──┬───────┬────────┘     └───────────────────┘
        │       │ async tasks
   ┌────▼──┐  ┌─▼──────────────┐
   │  PG   │  │  Celery Worker  │  Metadata extraction
   │  :5432│  │  Redis :6379    │  Email stubs
   └───────┘  └────────────────┘
   MinIO :9000  (document files)

   Prometheus · Grafana · Loki · Promtail  (observability)
```

### Workflow State Machine

```
DRAFT ──(employee)──► SUBMITTED ──(reviewer)──► UNDER_REVIEW
  ▲                                                  │
  │                                       ┌──────────┴──────────┐
  │                                 (approver)            (approver)
  │                                   APPROVED             REJECTED
  │                                       │                    │
  └───────────────────────────────────────┘──(employee/admin)──┘
                                  ARCHIVED (admin)
```

---

## Tech Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Frontend | Next.js + TypeScript + Tailwind CSS | 15 / 5 / 3.4 |
| Backend | FastAPI + Python | 0.115 / 3.12 |
| Worker | Celery | 5.4 |
| Database | PostgreSQL | 16 |
| Queue/Cache | Redis | 7 |
| Object Store | MinIO | latest |
| Proxy | Nginx | 1.27 |
| Containers | Docker + Docker Compose | 24+ / v2 |
| Orchestration | Kubernetes + Kustomize | — |
| GitOps | Argo CD | — |
| CI/CD | GitHub Actions | — |
| Metrics | Prometheus + Grafana | 2.55 / 11.3 |
| Logs | Loki + Promtail | 3.2 |
| Security | Trivy · Gitleaks · Bandit · Semgrep · Checkov | — |

---

## Quick Start

### Prerequisites

- Docker 24+ with Docker Compose v2
- Git

### Ubuntu / Linux

```bash
# Install Docker
sudo apt update && sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker $USER && newgrp docker

# Clone and start
git clone https://github.com/your-org/docuflow.git
cd docuflow

bash scripts/bootstrap.sh    # One-time setup
bash scripts/dev-up.sh       # Start all 11 services (takes ~3 min)
bash scripts/seed-data.sh    # Create demo users
```

### macOS / Windows

Install [Docker Desktop](https://docs.docker.com/get-docker/), then run the same commands above.

### Access

| Service | URL | Login |
|---------|-----|-------|
| **DocuFlow** | http://localhost | admin@docuflow.com / Admin@1234 |
| **API Docs** | http://localhost/api/docs | — |
| **Grafana** | http://localhost:3001 | admin / docuflow123 |
| **Prometheus** | http://localhost:9090 | — |
| **MinIO** | http://localhost:9001 | minioadmin / minioadmin123 |
| **Flower** | http://localhost:5555 | — |

### Demo accounts

| Email | Password | Role |
|-------|----------|------|
| admin@docuflow.com | Admin@1234 | Admin |
| approver@docuflow.com | Approver@1234 | Approver |
| reviewer@docuflow.com | Reviewer@1234 | Reviewer |
| employee@docuflow.com | Employee@1234 | Employee |

---

## Frontend

Next.js 15 App Router with TypeScript and Tailwind CSS.

### Pages

| Route | Description |
|-------|-------------|
| `/auth/login` | Login with JWT |
| `/auth/register` | Self-service registration |
| `/dashboard` | Stats cards + recent documents |
| `/documents` | Paginated list with search/filter |
| `/documents/upload` | Upload with drag & drop |
| `/documents/[id]` | Detail, workflow actions, comments, history |
| `/notifications` | In-app notification center |
| `/audit` | Audit log viewer |
| `/admin/users` | User management (admin only) |

### Key features

- **Route protection** — `middleware.ts` redirects unauthenticated users server-side
- **Auto token refresh** — Axios interceptor silently refreshes expired JWTs
- **Live notification badge** — polls every 30 seconds
- **Role-aware sidebar** — shows only pages relevant to your role
- **Workflow engine** — dynamically renders allowed status transitions per role
- **React Query** — caching, background refetch, optimistic updates

---

## Docker

```bash
make bootstrap    # First-time setup
make up           # Production-like stack (built images)
make dev          # Dev stack with hot reload
make down         # Stop
make down-v       # Stop + delete all volumes (data reset)
make logs         # Tail all logs
make health       # Check all services
```

Multi-stage Dockerfiles — non-root users, minimal images.

---

## Kubernetes

```bash
# Deploy
kubectl apply -k infra/k8s/overlays/staging
kubectl apply -k infra/k8s/overlays/prod

# Status
kubectl get pods -n docuflow-prod

# Rollback
bash scripts/rollback.sh --namespace docuflow-prod
```

Features: HPA (2–8 replicas), rolling updates, liveness/readiness probes,
non-root containers, resource limits, TopologySpreadConstraints.

### GitOps (Argo CD)

```bash
kubectl apply -f infra/argocd/base/project.yaml
kubectl apply -f infra/argocd/base/application.yaml
```

| Env | Branch | Sync |
|-----|--------|------|
| dev | any | Auto |
| staging | develop | Auto |
| production | main tag | Manual |

---

## CI/CD Pipeline

| Workflow | Trigger | Jobs |
|----------|---------|------|
| `ci.yml` | Every push/PR | Gitleaks · Bandit · Semgrep · Lint · Tests · Checkov · Docker build · Trivy |
| `deploy-staging.yml` | Push to `develop` | Deploy → smoke test |
| `deploy-production.yml` | Tag `v*.*.*` | Manual confirm → deploy → auto-rollback on failure |

---

## Monitoring & Observability

### Metrics

| Metric | Description |
|--------|-------------|
| `docuflow_http_requests_total` | Requests by method/path/status |
| `docuflow_http_request_duration_seconds` | Latency P50/P90/P99 |
| `docuflow_documents_total` | Docs created by type/department |
| `docuflow_workflow_transitions_total` | Transitions by status |

### Alerts

BackendDown · HighErrorRate (>5% 5xx) · SlowAPIResponse (P95 > 2s) ·
PostgresDown · RedisDown · DiskSpaceLow · HighMemoryUsage

### Logs (Loki)

```logql
{container="docuflow-backend"} |= "ERROR"
{container="docuflow-worker"} |= "Task failed"
```

---

## Security

| Control | Implementation |
|---------|---------------|
| Auth | JWT — 30 min access + 7 day refresh |
| Authorization | 4-role RBAC on every endpoint |
| Passwords | bcrypt hashing |
| Route protection | Next.js middleware (server-side) |
| File uploads | Extension whitelist + 50 MB limit |
| Rate limiting | Nginx: 30 rps API / 5 rpm auth |
| Security headers | HSTS · CSP · X-Frame-Options · X-Content-Type-Options |
| Containers | Non-root · read-only filesystem · drop ALL capabilities |
| Secrets | Never committed — use Vault/External Secrets in production |
| SAST | Bandit + Semgrep in CI |
| Container scan | Trivy in CI |
| IaC scan | Checkov in CI |
| Secret scan | Gitleaks in CI |

---

## API Reference

Full interactive docs at **http://localhost/api/docs**

```
POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/refresh
GET  /api/v1/auth/me

GET  /api/v1/documents              ?page &page_size &status &document_type &search
POST /api/v1/documents              multipart/form-data
GET  /api/v1/documents/:id
GET  /api/v1/documents/:id/download

GET  /api/v1/documents/:id/workflow/allowed-transitions
POST /api/v1/documents/:id/workflow/transition
GET  /api/v1/documents/:id/workflow/history

GET  /api/v1/documents/:id/comments
POST /api/v1/documents/:id/comments

GET  /api/v1/notifications
POST /api/v1/notifications/read-all

GET  /api/v1/audit
GET  /api/v1/admin/users
PATCH /api/v1/admin/users/:id

GET  /health
GET  /metrics
```

---

## Project Structure

```
docuflow/
├── apps/
│   ├── backend/             FastAPI + Celery
│   │   ├── app/
│   │   │   ├── api/v1/      REST endpoints
│   │   │   ├── core/        Config · Security · Dependencies
│   │   │   ├── models/      SQLAlchemy ORM models
│   │   │   ├── schemas/     Pydantic schemas
│   │   │   ├── services/    Business logic layer
│   │   │   ├── utils/       MinIO · Metadata extractor · Metrics
│   │   │   └── worker/      Celery app + tasks
│   │   ├── alembic/         DB migrations
│   │   ├── tests/           Unit + integration tests
│   │   └── Dockerfile
│   └── frontend/            Next.js 15
│       └── src/
│           ├── app/         Pages + layouts
│           ├── components/  UI components
│           ├── hooks/       React hooks
│           ├── lib/         API client · Auth · Utils
│           ├── middleware.ts Route protection
│           └── types/       TypeScript types
├── infra/
│   ├── docker/nginx/        Nginx config
│   ├── k8s/base/            K8s manifests
│   ├── k8s/overlays/        dev · staging · prod
│   └── argocd/              GitOps definitions
├── monitoring/              Prometheus · Grafana · Loki · Promtail · Alerts
├── scripts/                 bootstrap · dev-up · dev-down · seed
│                            backup-db · restore-db · check-health · rollback
├── docs/                    architecture · deployment · monitoring
│                            security · api-overview · runbooks
├── .github/workflows/       ci · deploy-staging · deploy-production
├── docker-compose.yml       Full stack (11 services)
├── docker-compose.dev.yml   Hot-reload overrides
├── Makefile                 Convenience commands
└── requirements.txt         Python dependencies
```

---

## Screenshots

> Add screenshots after running the app.

| Login | Dashboard | Documents |
|-------|-----------|-----------|
| `[screenshot]` | `[screenshot]` | `[screenshot]` |

---

## Future Improvements

| Feature | Description |
|---------|-------------|
| OCR / AI extraction | Replace rule-based extractor with Tesseract or Transformer/ GPT vision 4 |
| Email notifications | Wire SMTP/SendGrid to Celery task stub |
| Document versioning | File revision history |
| Digital signatures | DocuSign / OpenSign integration |
| SSO / SAML | Keycloak or Auth0 |
| Full-text search | Elasticsearch or pg_trgm |
| PDF preview | In-browser preview |
| Webhooks | ERP/HRIS outbound hooks |
| Multi-tenancy | Per-organization isolation |
| Terraform | AWS/GCP/Azure IaC |
| Mobile | React Native companion app |

---

## Contributing

```bash
git checkout -b feature/your-feature
# make changes
git commit -m "feat: describe your change"
git push origin feature/your-feature
# open PR → develop
```

CI must pass before merge. Use conventional commits.

---

## License

MIT — see [LICENSE](LICENSE)

---

<p align="center">FastAPI · Next.js · PostgreSQL · Redis · MinIO · Docker · Kubernetes</p>
