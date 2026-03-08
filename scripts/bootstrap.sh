#!/usr/bin/env bash
# bootstrap.sh — One-time setup for DocuFlow development environment
set -euo pipefail

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
log()  { echo -e "${GREEN}[bootstrap]${NC} $*"; }
warn() { echo -e "${YELLOW}[bootstrap]${NC} $*"; }
die()  { echo -e "${RED}[bootstrap] ERROR:${NC} $*" >&2; exit 1; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

log "Checking prerequisites..."
command -v docker >/dev/null 2>&1 || die "Docker not found. Install from https://docs.docker.com/get-docker/"
command -v docker-compose >/dev/null 2>&1 || command -v docker compose >/dev/null 2>&1 || die "Docker Compose not found"
command -v git >/dev/null 2>&1 || die "git not found"

log "Setting up environment files..."
cd "$PROJECT_ROOT"

if [ ! -f apps/backend/.env ]; then
    cp apps/backend/.env.example apps/backend/.env
    # Generate a secure SECRET_KEY
    if command -v openssl >/dev/null 2>&1; then
        SECRET=$(openssl rand -hex 32)
        sed -i "s|change-me-use-openssl-rand-hex-32|${SECRET}|g" apps/backend/.env
        log "Generated secure SECRET_KEY"
    else
        warn "openssl not found — please manually set SECRET_KEY in apps/backend/.env"
    fi
    log "Created apps/backend/.env"
fi

if [ ! -f apps/frontend/.env.local ]; then
    cp apps/frontend/.env.example apps/frontend/.env.local
    log "Created apps/frontend/.env.local"
fi

log "Pulling Docker images..."
docker compose pull --ignore-pull-failures || warn "Some images could not be pulled"

log "Building application images..."
docker compose build --parallel

log "Bootstrap complete! Run ./scripts/dev-up.sh to start the stack."
