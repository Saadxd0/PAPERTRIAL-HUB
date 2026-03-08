# API Overview

The DocuFlow REST API is built with FastAPI and fully documented via OpenAPI (Swagger UI).

**Interactive docs**: http://localhost/api/docs
**OpenAPI JSON**: http://localhost/api/openapi.json

## Base URL

```
http://localhost/api/v1
```

## Authentication

All endpoints (except `/auth/register`, `/auth/login`, `/auth/refresh`) require a Bearer token:

```
Authorization: Bearer <access_token>
```

### Login Flow

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@company.com",
  "password": "Password123"
}

Response 200:
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer"
}
```

## Common Patterns

### Pagination

List endpoints return paginated responses:

```
GET /documents?page=1&page_size=20

{
  "items": [...],
  "total": 142,
  "page": 1,
  "page_size": 20,
  "total_pages": 8
}
```

### Filtering

```
GET /documents?status=submitted&document_type=invoice&priority=high&department=Finance&search=acme
```

### Error Format

```json
{
  "detail": "Document not found"
}
```

Or for validation errors:
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

## Workflow Transition API

```http
# Get allowed transitions for your role
GET /api/v1/documents/{id}/workflow/allowed-transitions

Response:
{
  "current_status": "submitted",
  "allowed_transitions": ["under_review"],
  "role": "reviewer"
}

# Perform transition
POST /api/v1/documents/{id}/workflow/transition
{
  "to_status": "under_review",
  "comment": "Starting review — looks complex"
}
```

## File Upload

```http
POST /api/v1/documents
Content-Type: multipart/form-data

Fields:
  file: <binary>
  title: "Invoice from Acme Corp"
  document_type: "invoice"
  priority: "high"
  department: "Finance"
  description: "Q4 vendor payment"
  tags: "q4,vendor,urgent"
```

## Download

```http
GET /api/v1/documents/{id}/download

Response:
{
  "download_url": "http://minio:9000/...",
  "file_name": "invoice.pdf",
  "expires_in": 3600
}
```

## HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad request / validation error |
| 401 | Not authenticated |
| 403 | Forbidden (wrong role) |
| 404 | Resource not found |
| 422 | Unprocessable entity (invalid input) |
| 500 | Internal server error |
