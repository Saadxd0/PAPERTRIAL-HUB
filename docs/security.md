# Security Guide

## Authentication & Authorization

### JWT Token Flow

```
Login → access_token (30min) + refresh_token (7 days)
Request → Authorization: Bearer <access_token>
Expired → POST /auth/refresh → new access_token
```

### Role-Based Access Control

| Resource | Employee | Reviewer | Approver | Admin |
|----------|----------|----------|----------|-------|
| Upload document | ✓ | ✓ | ✓ | ✓ |
| View own documents | ✓ | ✓ | ✓ | ✓ |
| View all documents | ✗ | ✓ | ✓ | ✓ |
| Submit document | ✓ | ✓ | ✓ | ✓ |
| Review document | ✗ | ✓ | ✓ | ✓ |
| Approve/Reject | ✗ | ✗ | ✓ | ✓ |
| View audit logs | ✗ | ✓ | ✓ | ✓ |
| Manage users | ✗ | ✗ | ✗ | ✓ |
| Override status | ✗ | ✗ | ✗ | ✓ |

## Application Security

### File Upload Validation

```python
ALLOWED_EXTENSIONS = [".pdf", ".docx", ".doc", ".png", ".jpg", ".jpeg", ".tiff"]
MAX_UPLOAD_SIZE_MB = 50
```

Files are validated by extension, not MIME type spoofing. In production, add `python-magic` for deep MIME type validation.

### Password Policy

- Minimum 8 characters
- At least one uppercase letter
- At least one digit
- bcrypt hashing with default cost factor 12

### SQL Injection Prevention

All database queries use SQLAlchemy's parameterized ORM — no raw SQL concatenation.

### Rate Limiting (Nginx)

```nginx
limit_req_zone $binary_remote_addr zone=api:10m rate=30r/s;    # General API
limit_req_zone $binary_remote_addr zone=auth:10m rate=5r/m;    # Login endpoint
```

## Infrastructure Security

### Container Security

- All containers run as non-root users (UID 1000/1001)
- Read-only root filesystem in Kubernetes
- `capabilities: drop: [ALL]`
- `allowPrivilegeEscalation: false`

### Secrets Management

**Never commit real secrets.** In production, use one of:

1. **Kubernetes Sealed Secrets**
   ```bash
   kubeseal --format=yaml < secret.yaml > sealed-secret.yaml
   ```

2. **External Secrets Operator** (AWS Secrets Manager, HashiCorp Vault)
   ```yaml
   apiVersion: external-secrets.io/v1beta1
   kind: ExternalSecret
   spec:
     secretStoreRef:
       name: vault-backend
   ```

3. **HashiCorp Vault**

### Network Security

- Services communicate only on the internal Docker/K8s network
- MinIO and PostgreSQL are not exposed externally
- Nginx restricts `/metrics` to internal subnets

### Security Headers (Nginx)

```
X-Frame-Options: SAMEORIGIN
X-XSS-Protection: 1; mode=block
X-Content-Type-Options: nosniff
Referrer-Policy: no-referrer-when-downgrade
Content-Security-Policy: default-src 'self' ...
Strict-Transport-Security: max-age=31536000; includeSubDomains
```

## DevSecOps Toolchain

| Tool | What it scans | When |
|------|--------------|------|
| **Gitleaks** | Secrets in git history | Every CI run |
| **Bandit** | Python security issues | Every CI run |
| **Semgrep** | Multi-language SAST | Every CI run |
| **Trivy** | Docker image CVEs | After Docker build |
| **Checkov** | K8s/IaC misconfigurations | Every CI run |

### Running Security Scans Locally

```bash
# Gitleaks
docker run -v .:/repo zricethezav/gitleaks:latest detect --source /repo

# Bandit
cd apps/backend && bandit -r app -ll

# Semgrep
semgrep --config=auto apps/backend/app

# Trivy
trivy image ghcr.io/your-org/docuflow-backend:latest

# Checkov
checkov -d infra/k8s --framework kubernetes
```
