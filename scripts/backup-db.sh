#!/usr/bin/env bash
# backup-db.sh — Create a timestamped PostgreSQL backup
set -euo pipefail

GREEN='\033[0;32m'; RED='\033[0;31m'; NC='\033[0m'
log() { echo -e "${GREEN}[backup]${NC} $*"; }
die() { echo -e "${RED}[backup] ERROR:${NC} $*" >&2; exit 1; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

BACKUP_DIR="${BACKUP_DIR:-${PROJECT_ROOT}/backups}"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/docuflow_${TIMESTAMP}.dump"

mkdir -p "$BACKUP_DIR"

log "Starting PostgreSQL backup..."
docker compose -f "${PROJECT_ROOT}/docker-compose.yml" exec -T postgres \
    pg_dump -U docuflow -Fc docuflow > "$BACKUP_FILE" || die "pg_dump failed"

SIZE=$(du -sh "$BACKUP_FILE" | cut -f1)
log "Backup created: ${BACKUP_FILE} (${SIZE})"

# Retain only last 10 backups
find "$BACKUP_DIR" -name "docuflow_*.dump" | sort -r | tail -n +11 | xargs -r rm -f
log "Backup retention: kept last 10 backups"
