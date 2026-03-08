# DocuFlow Architecture

## System Overview

DocuFlow follows a microservice-oriented monorepo with clear separation of concerns.
All services communicate over a private Docker/Kubernetes network. Only Nginx is
exposed to the public internet.

## Component Responsibilities

### Nginx (Reverse Proxy)
- Single entry point for all traffic
- Rate limiting: 30 rps (API), 5 rpm (auth endpoints)
- Security headers: HSTS, CSP, X-Frame-Options, X-Content-Type-Options
- File upload limit: 55MB (slightly above app limit to avoid proxy truncation)
- Forwards `/api/*` to backend, everything else to frontend

### FastAPI Backend
- Stateless REST API (horizontally scalable)
- JWT authentication + role-based authorization
- Async PostgreSQL via SQLAlchemy + asyncpg
- File uploads streamed directly to MinIO
- Prometheus metrics at `/metrics`
- Structured JSON logging (Loki-compatible)

### Next.js Frontend
- Server-side rendered + client-side routing (App Router)
- API calls proxied through Next.js rewrites → avoids CORS in production
- JWT stored in httpOnly-like cookies via `js-cookie`
- Automatic token refresh via Axios interceptor
- React Query for server state management

### Celery Worker
- Subscribes to `metadata` and `notifications` queues in Redis
- Pulls file from MinIO, runs metadata extractor, writes results to DB
- Retries up to 3 times with exponential backoff
- Graceful shutdown: 60s termination grace period

### PostgreSQL
- Primary datastore for all application data
- Full-text search via `pg_trgm` extension
- Alembic for schema migrations

### Redis
- Celery broker (DB 1) and result backend (DB 2)
- Application caching (DB 0, future)
- LRU eviction policy, 256MB max memory

### MinIO
- S3-compatible object store for document files
- Objects stored under `documents/{uuid}/{filename}`
- Presigned URLs for time-limited downloads (1 hour TTL)

## Data Model

```
users
  id, email, username, full_name, hashed_password
  role (admin|approver|reviewer|employee)
  department, is_active, created_at, last_login

documents
  id, title, document_type, status, priority
  department, description, tags (JSON)
  file_name, file_path, file_size, file_type
  minio_bucket, minio_object_key
  extracted_metadata (JSON), metadata_extracted
  owner_id → users, assigned_reviewer_id → users
  assigned_approver_id → users
  timestamps: created_at, updated_at, submitted_at,
              reviewed_at, approved_at

workflow_transitions
  id, document_id → documents
  performed_by_id → users
  from_status, to_status, comment, created_at

comments
  id, document_id, author_id → users
  comment_type, content, is_internal
  created_at, updated_at

notifications
  id, user_id, document_id
  notification_type, title, message
  is_read, created_at, read_at

audit_logs
  id, action, user_id, document_id
  resource_type, resource_id
  description, metadata (JSON)
  ip_address, user_agent, created_at
```

## Workflow State Machine

```
                    ┌──────────┐
                    │  DRAFT   │ ◄─────────── Employee/Admin (reopen)
                    └────┬─────┘
                         │ Employee submits
                    ┌────▼──────────┐
                    │  SUBMITTED   │ ◄──── Reviewer (return)
                    └────┬──────────┘
                         │ Reviewer starts
                    ┌────▼───────────┐
                    │  UNDER REVIEW │
                    └────┬──────────┘
                    ┌────┴────┐
           Approver │         │ Approver
           approves ▼         ▼ rejects
           ┌──────────┐  ┌──────────┐
           │ APPROVED │  │ REJECTED │
           └────┬─────┘  └────┬─────┘
                │              │ Employee reopens
                │         ┌────▼─────┐
                │         │   DRAFT  │
                │         └──────────┘
           Admin archives
           ┌────▼──────┐
           │ ARCHIVED  │
           └───────────┘
```

## Security Architecture

```
Internet
  │
  ▼
[Nginx] — TLS termination, rate limiting, security headers
  │
  ├─ /api/* → [FastAPI] — JWT validation, RBAC, input validation
  │              │
  │              ├─ [PostgreSQL] — encrypted at rest (prod)
  │              ├─ [MinIO] — private bucket, presigned URLs
  │              └─ [Redis] — auth token cache
  │
  └─ / → [Next.js] — CSP headers, no direct DB access
```

## Deployment Tiers

| Tier | Replicas | Sync | Branch |
|------|----------|------|--------|
| dev | 1 | Auto | any |
| staging | 1 | Auto | develop |
| prod | 3 | Manual | main tag |
