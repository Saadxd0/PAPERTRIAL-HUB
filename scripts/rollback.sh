#!/usr/bin/env bash
# rollback.sh — Roll back a Kubernetes deployment
set -euo pipefail

GREEN='\033[0;32m'; RED='\033[0;31m'; YELLOW='\033[1;33m'; NC='\033[0m'
log()  { echo -e "${GREEN}[rollback]${NC} $*"; }
warn() { echo -e "${YELLOW}[rollback]${NC} $*"; }
die()  { echo -e "${RED}[rollback] ERROR:${NC} $*" >&2; exit 1; }

NAMESPACE="${NAMESPACE:-docuflow-prod}"
DEPLOYMENT="${1:-}"

usage() {
    echo "Usage: $0 [deployment] [--namespace <ns>]"
    echo "  deployment:  backend | frontend | worker | all (default: all)"
    echo "  --namespace: Kubernetes namespace (default: docuflow-prod)"
    exit 1
}

# Parse args
while [[ $# -gt 0 ]]; do
    case $1 in
        --namespace|-n) NAMESPACE="$2"; shift 2 ;;
        backend|frontend|worker|all) DEPLOYMENT="$1"; shift ;;
        --help|-h) usage ;;
        *) die "Unknown argument: $1" ;;
    esac
done

DEPLOYMENT="${DEPLOYMENT:-all}"

rollback_one() {
    local name="$1"
    log "Rolling back ${name} in namespace ${NAMESPACE}..."
    kubectl rollout undo "deployment/docuflow-${name}" -n "$NAMESPACE"
    kubectl rollout status "deployment/docuflow-${name}" -n "$NAMESPACE" --timeout=5m
    log "${name} rollback complete."
}

warn "Rolling back '${DEPLOYMENT}' in namespace '${NAMESPACE}'"
warn "Press Ctrl+C within 5 seconds to cancel..."
sleep 5

case "$DEPLOYMENT" in
    all) rollback_one backend; rollback_one frontend; rollback_one worker ;;
    backend|frontend|worker) rollback_one "$DEPLOYMENT" ;;
    *) usage ;;
esac

log "Rollback complete!"
