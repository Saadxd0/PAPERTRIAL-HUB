#!/usr/bin/env bash
# dev-up.sh — Start the complete DocuFlow development stack
set -euo pipefail

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
log()  { echo -e "${GREEN}[dev-up]${NC} $*"; }
info() { echo -e "${CYAN}[dev-up]${NC} $*"; }
warn() { echo -e "${YELLOW}[dev-up]${NC} $*"; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

# Check .env exists
if [ ! -f apps/backend/.env ]; then
    warn ".env not found. Running bootstrap first..."
    bash scripts/bootstrap.sh
fi

log "Starting DocuFlow stack..."
docker compose up -d

log "Waiting for services to be healthy..."
TIMEOUT=120
ELAPSED=0
while [ $ELAPSED -lt $TIMEOUT ]; do
    if docker compose ps --format "{{.Status}}" | grep -qv "healthy\|running"; then
        sleep 5
        ELAPSED=$((ELAPSED + 5))
    else
        break
    fi
done

log "Stack is up. Run 'bash scripts/seed-data.sh' to add demo users."

echo ""
info "╔══════════════════════════════════════════════════════════╗"
info "║           DocuFlow is running!                           ║"
info "╠══════════════════════════════════════════════════════════╣"
info "║  Application:   http://localhost                         ║"
info "║  API Docs:      http://localhost/api/docs                ║"
info "║  MinIO Console: http://localhost:9001                    ║"
info "║  Grafana:       http://localhost:3001  (admin/docuflow123)║"
info "║  Prometheus:    http://localhost:9090                    ║"
info "║  Flower:        http://localhost:5555                    ║"
info "╠══════════════════════════════════════════════════════════╣"
info "║  Demo Users:                                             ║"
info "║    admin@docuflow.com     / Admin@1234                   ║"
info "║    approver@docuflow.com  / Approver@1234                ║"
info "║    reviewer@docuflow.com  / Reviewer@1234                ║"
info "║    employee@docuflow.com  / Employee@1234                ║"
info "╚══════════════════════════════════════════════════════════╝"
