#!/usr/bin/env bash
# dev-down.sh — Stop DocuFlow development stack
set -euo pipefail

GREEN='\033[0;32m'; NC='\033[0m'
log() { echo -e "${GREEN}[dev-down]${NC} $*"; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

REMOVE_VOLUMES=false
if [[ "${1:-}" == "--volumes" || "${1:-}" == "-v" ]]; then
    REMOVE_VOLUMES=true
fi

log "Stopping DocuFlow stack..."

if $REMOVE_VOLUMES; then
    log "Removing containers and volumes (data will be deleted)..."
    docker compose down --volumes --remove-orphans
else
    docker compose down --remove-orphans
fi

log "DocuFlow stack stopped."
if ! $REMOVE_VOLUMES; then
    echo "  Tip: Use --volumes to also remove data volumes"
fi
