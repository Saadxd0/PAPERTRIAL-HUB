"""Prometheus metrics for the DocuFlow API."""

from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, generate_latest, CONTENT_TYPE_LATEST

# Registry
REGISTRY = CollectorRegistry(auto_describe=True)

# HTTP metrics
http_requests_total = Counter(
    "docuflow_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
)

http_request_duration_seconds = Histogram(
    "docuflow_http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
)

# Business metrics
documents_total = Counter(
    "docuflow_documents_total",
    "Total documents created",
    ["document_type", "department"],
)

documents_by_status = Gauge(
    "docuflow_documents_by_status",
    "Current document count by status",
    ["status"],
)

workflow_transitions_total = Counter(
    "docuflow_workflow_transitions_total",
    "Total workflow transitions",
    ["from_status", "to_status"],
)

active_users = Gauge(
    "docuflow_active_users",
    "Number of active users",
)

celery_tasks_total = Counter(
    "docuflow_celery_tasks_total",
    "Total Celery tasks",
    ["task_name", "status"],
)
