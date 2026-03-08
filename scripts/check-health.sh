#!/usr/bin/env bash
# check-health.sh — Validate all DocuFlow services are healthy
set -euo pipefail

GREEN='\033[0;32m'; RED='\033[0;31m'; YELLOW='\033[1;33m'; NC='\033[0m'
OK()   { echo -e "  ${GREEN}✓${NC} $*"; }
FAIL() { echo -e "  ${RED}✗${NC} $*"; FAILURES=$((FAILURES+1)); }
INFO() { echo -e "  ${YELLOW}→${NC} $*"; }

BASE_URL="${BASE_URL:-http://localhost}"
FAILURES=0

echo ""
echo "DocuFlow Health Check"
echo "═══════════════════════════════════════"

# Backend API
echo ""
echo "Backend API:"
if curl -sf "${BASE_URL}/health" | grep -q "healthy"; then
    OK "Health endpoint: OK"
else
    FAIL "Health endpoint: UNREACHABLE"
fi

if curl -sf "${BASE_URL}/ready" | grep -q "ready"; then
    OK "Ready endpoint: OK"
else
    FAIL "Ready endpoint: UNREACHABLE"
fi

if curl -sf "${BASE_URL}/api/docs" >/dev/null 2>&1; then
    OK "OpenAPI docs: OK"
else
    FAIL "OpenAPI docs: UNREACHABLE"
fi

# Docker services
echo ""
echo "Docker Services:"
for service in postgres redis minio backend worker frontend nginx prometheus grafana loki; do
    STATUS=$(docker compose ps "$service" --format "{{.Status}}" 2>/dev/null || echo "not found")
    if echo "$STATUS" | grep -qi "healthy\|running\|up"; then
        OK "$service: $STATUS"
    else
        FAIL "$service: $STATUS"
    fi
done

# Monitoring
echo ""
echo "Monitoring:"
if curl -sf "http://localhost:9090/-/healthy" >/dev/null 2>&1; then
    OK "Prometheus: healthy"
else
    FAIL "Prometheus: unreachable"
fi

if curl -sf "http://localhost:3001/api/health" >/dev/null 2>&1; then
    OK "Grafana: healthy"
else
    FAIL "Grafana: unreachable"
fi

if curl -sf "http://localhost:3100/ready" >/dev/null 2>&1; then
    OK "Loki: healthy"
else
    FAIL "Loki: unreachable"
fi

echo ""
echo "═══════════════════════════════════════"
if [ $FAILURES -eq 0 ]; then
    echo -e "${GREEN}All checks passed!${NC}"
else
    echo -e "${RED}${FAILURES} check(s) failed.${NC}"
    exit 1
fi
