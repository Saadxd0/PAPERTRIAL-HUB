#!/usr/bin/env bash
# restore-db.sh — Restore PostgreSQL from a backup dump
set -euo pipefail

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
log()  { echo -e "${GREEN}[restore]${NC} $*"; }
warn() { echo -e "${YELLOW}[restore]${NC} $*"; }
die()  { echo -e "${RED}[restore] ERROR:${NC} $*" >&2; exit 1; }

BACKUP_FILE="${1:-}"
[ -z "$BACKUP_FILE" ] && die "Usage: $0 <backup_file.dump>"
[ -f "$BACKUP_FILE" ] || die "Backup file not found: $BACKUP_FILE"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

warn "This will OVERWRITE the current database. Press Ctrl+C within 5 seconds to cancel..."
sleep 5

log "Restoring from: $BACKUP_FILE"

log "Dropping and recreating database..."
docker compose -f "${PROJECT_ROOT}/docker-compose.yml" exec -T postgres \
    psql -U docuflow -c "DROP DATABASE IF EXISTS docuflow_restore;" postgres 2>/dev/null || true
docker compose -f "${PROJECT_ROOT}/docker-compose.yml" exec -T postgres \
    psql -U docuflow -c "CREATE DATABASE docuflow_restore;" postgres

log "Restoring backup..."
docker compose -f "${PROJECT_ROOT}/docker-compose.yml" exec -T postgres \
    pg_restore -U docuflow -d docuflow_restore --no-owner --role=docuflow \
    < "$BACKUP_FILE" || warn "Some restore warnings (may be non-fatal)"

log "Swapping databases..."
docker compose -f "${PROJECT_ROOT}/docker-compose.yml" exec -T postgres \
    psql -U docuflow -c "
        SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='docuflow' AND pid <> pg_backend_pid();
        DROP DATABASE IF EXISTS docuflow;
        ALTER DATABASE docuflow_restore RENAME TO docuflow;
    " postgres

log "Restore complete!"
warn "Restart the backend to reconnect: docker compose restart backend worker"
