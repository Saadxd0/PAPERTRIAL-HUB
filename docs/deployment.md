# Deployment Guide

## Environments

| Environment | Branch | Sync | Namespace |
|-------------|--------|------|-----------|
| Development | any | Manual | docuflow-dev |
| Staging | develop | Automated | docuflow-staging |
| Production | main tag | Manual approval | docuflow-prod |

## Docker Compose (Local / Single Host)

```bash
# Start
docker compose up -d

# Update to new image
docker compose pull && docker compose up -d

# Stop
docker compose down
```

## Kubernetes Deployment

### Prerequisites

- kubectl configured with cluster access
- Cluster running nginx-ingress-controller
- cert-manager (for TLS)
- Argo CD (optional, for GitOps)

### Manual Deployment

```bash
# 1. Create secrets (use your secrets manager in production)
kubectl create secret generic docuflow-secrets \
  --from-literal=SECRET_KEY="$(openssl rand -hex 32)" \
  --from-literal=POSTGRES_PASSWORD="strong-password" \
  --from-literal=MINIO_ACCESS_KEY="minio-access-key" \
  --from-literal=MINIO_SECRET_KEY="minio-secret-key" \
  -n docuflow-prod

# 2. Deploy
kubectl apply -k infra/k8s/overlays/prod

# 3. Verify
kubectl get pods -n docuflow-prod
kubectl rollout status deployment/docuflow-backend -n docuflow-prod
```

### GitOps with Argo CD

```bash
# Install Argo CD
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Apply DocuFlow project and app
kubectl apply -f infra/argocd/base/project.yaml
kubectl apply -f infra/argocd/base/application.yaml

# Staging — auto syncs from develop
# Production — must be manually synced from Argo CD UI or CLI
argocd app sync docuflow-prod
```

## CI/CD Pipeline

The CI pipeline runs on every push/PR:

1. **Gitleaks** — secret scan
2. **Bandit + Semgrep** — SAST
3. **Backend lint + tests**
4. **Frontend lint + type-check + tests**
5. **Checkov** — IaC scan
6. **Docker build** (push to GHCR on non-PR)
7. **Trivy** — container vulnerability scan

Production deploy requires:
- CI passes on `main`
- A git tag `v*.*.*` pushed
- Manual workflow dispatch confirmation

## Database Migrations in CI

```bash
# Run migrations before deployment
kubectl exec -n docuflow-prod deployment/docuflow-backend -- alembic upgrade head
```

## Rollback

```bash
# Quick rollback (K8s)
bash scripts/rollback.sh --namespace docuflow-prod

# Database rollback
bash scripts/restore-db.sh backups/docuflow_20241201_120000.dump
```

## Scaling

```bash
# Manual scale
kubectl scale deployment docuflow-backend --replicas=5 -n docuflow-prod

# HPA auto-scales based on CPU (70%) and memory (80%) with max 8 replicas
kubectl get hpa -n docuflow-prod
```
