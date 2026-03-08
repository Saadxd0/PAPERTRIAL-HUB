# Monitoring & Observability Guide

## Stack

| Component | Port | Purpose |
|-----------|------|---------|
| Prometheus | 9090 | Metrics collection and alerting |
| Grafana | 3001 | Dashboards and visualization |
| Loki | 3100 | Log aggregation |
| Promtail | 9080 | Log shipping to Loki |

## Prometheus Metrics

The backend exposes custom metrics at `GET /metrics`.

### Available Metrics

```
# HTTP metrics
docuflow_http_requests_total{method, endpoint, status_code}
docuflow_http_request_duration_seconds{method, endpoint}

# Business metrics
docuflow_documents_total{document_type, department}
docuflow_documents_by_status{status}
docuflow_workflow_transitions_total{from_status, to_status}
docuflow_active_users
docuflow_celery_tasks_total{task_name, status}
```

### Useful PromQL Queries

```promql
# Request rate
rate(docuflow_http_requests_total[5m])

# Error rate (5xx)
sum(rate(docuflow_http_requests_total{status_code=~"5.."}[5m]))
/
sum(rate(docuflow_http_requests_total[5m]))

# P95 latency
histogram_quantile(0.95, rate(docuflow_http_request_duration_seconds_bucket[5m]))

# Documents approved in last 24h
increase(docuflow_workflow_transitions_total{to_status="approved"}[24h])

# Worker task failure rate
rate(docuflow_celery_tasks_total{status="failure"}[10m])
```

## Grafana Dashboards

### Accessing Grafana

URL: http://localhost:3001
Credentials: admin / docuflow123

### Pre-provisioned Dashboards

Dashboards are auto-provisioned from `monitoring/grafana/dashboards/`:

- **DocuFlow Overview** — High-level app metrics
  - HTTP request rate by status code
  - API latency P50/P90/P99
  - Documents created / workflow transitions

### Importing Additional Dashboards

Useful community dashboards:
- PostgreSQL: Grafana dashboard ID `9628`
- Redis: Grafana dashboard ID `11835`
- Node Exporter: Grafana dashboard ID `1860`
- Nginx: Grafana dashboard ID `9614`

## Loki Log Queries

Access via Grafana → Explore → Select Loki datasource.

```logql
# All errors
{container="docuflow-backend"} |= "ERROR"

# Slow requests (>1s)
{container="docuflow-backend"} | json | request_time > 1

# Auth events
{container="docuflow-backend"} |= "user_login"

# Workflow changes
{container="docuflow-backend"} |= "status_changed"

# Worker task failures
{container="docuflow-worker"} |= "Task failed"

# Last 5 minutes of backend logs
{container="docuflow-backend"} | last 5m
```

## Alerting

Alert rules are defined in `monitoring/alerts/docuflow.yml` and auto-loaded by Prometheus.

### Configured Alerts

| Alert | Condition | Severity |
|-------|-----------|----------|
| BackendDown | up == 0 for 1m | critical |
| HighErrorRate | >5% 5xx for 5m | warning |
| SlowAPIResponse | P95 > 2s for 5m | warning |
| HighDocumentRejectionRate | >30% rejections for 30m | warning |
| PostgresDown | up == 0 for 1m | critical |
| RedisDown | up == 0 for 1m | critical |
| HighMemoryUsage | >90% for 5m | warning |
| DiskSpaceLow | <15% free for 5m | warning |

### Connecting Alertmanager

To route alerts to Slack/PagerDuty, configure `alertmanager.yml`:

```yaml
route:
  receiver: slack-critical
receivers:
  - name: slack-critical
    slack_configs:
      - api_url: <webhook>
        channel: '#alerts'
        title: 'DocuFlow Alert: {{ .GroupLabels.alertname }}'
```

## Health Endpoints

```
GET /health   → {"status": "healthy", "version": "1.0.0"}
GET /ready    → {"status": "ready"}
```

Used by Kubernetes readiness/liveness probes and uptime monitors.
