# Runbooks

## RB-001: Backend Service Down

**Alert**: `BackendDown`

**Steps**:
1. Check pod status: `kubectl get pods -n docuflow-prod -l app=docuflow-backend`
2. View logs: `kubectl logs -n docuflow-prod -l app=docuflow-backend --tail=100`
3. Check events: `kubectl describe pod <pod-name> -n docuflow-prod`
4. Check database connectivity: `kubectl exec -n docuflow-prod <pod> -- python -c "from app.db.session import engine; print('DB OK')"`
5. If OOMKilled: increase memory limits, check for memory leaks
6. If CrashLoopBackOff: check startup logs, verify environment variables

**Rollback**: `bash scripts/rollback.sh backend`

---

## RB-002: High Error Rate (5xx)

**Alert**: `HighErrorRate`

**Steps**:
1. Check logs: `{container="docuflow-backend"} |= "ERROR"` in Grafana/Loki
2. Identify endpoint causing errors via Prometheus: `rate(docuflow_http_requests_total{status_code=~"5.."}[5m])`
3. Check database: `kubectl exec -n docuflow-prod postgres-0 -- pg_isready -U docuflow`
4. Check Redis: `kubectl exec -n docuflow-prod redis-0 -- redis-cli ping`
5. Check MinIO: `curl http://minio-service:9000/minio/health/live`

---

## RB-003: Celery Worker Stuck

**Alert**: Tasks not being processed

**Steps**:
1. Check active tasks: `docker compose exec worker celery -A app.worker.celery_app inspect active`
2. Check queue depth: `docker compose exec redis redis-cli llen celery`
3. Check worker logs: `docker compose logs -f worker`
4. Purge stuck tasks (caution): `docker compose exec worker celery -A app.worker.celery_app purge`
5. Restart worker: `docker compose restart worker` or `kubectl rollout restart deployment/docuflow-worker -n docuflow-prod`

---

## RB-004: Database Backup

**Frequency**: Daily (automate with a CronJob in production)

```bash
# Manual backup
bash scripts/backup-db.sh

# Verify backup
ls -la backups/

# Restore (caution — overwrites data)
bash scripts/restore-db.sh backups/docuflow_20241201_120000.dump
```

---

## RB-005: Disk Space Low

**Alert**: `DiskSpaceLow`

**Steps**:
1. Identify large directories: `df -h` and `du -sh /var/lib/docker/*`
2. Clean Docker: `docker system prune -af --volumes` (caution in prod)
3. Archive old documents in MinIO
4. Expand PVC: `kubectl edit pvc postgres-pvc -n docuflow-prod`

---

## RB-006: Certificate Expiry

**For production with cert-manager**:

```bash
# Check cert expiry
kubectl get certificate -n docuflow-prod

# Force renewal
kubectl delete secret docuflow-tls -n docuflow-prod
# cert-manager will auto-renew
```

---

## RB-007: Scaling Under Load

```bash
# Immediate manual scale
kubectl scale deployment docuflow-backend --replicas=6 -n docuflow-prod

# Check HPA status
kubectl get hpa -n docuflow-prod -w

# View resource usage
kubectl top pods -n docuflow-prod
```

---

## RB-008: Security Incident — Compromised JWT Secret

1. Immediately rotate SECRET_KEY in secrets manager
2. Update Kubernetes secret: `kubectl create secret generic docuflow-secrets --from-literal=SECRET_KEY="new-key" -n docuflow-prod --dry-run=client -o yaml | kubectl apply -f -`
3. Rolling restart: `kubectl rollout restart deployment -n docuflow-prod`
4. All existing tokens are immediately invalidated — users must re-login
5. Review audit logs for suspicious activity: `{container="docuflow-backend"} |= "user_login"`
