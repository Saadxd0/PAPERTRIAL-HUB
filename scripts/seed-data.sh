#!/usr/bin/env bash
# seed-data.sh — Populate DocuFlow with demo users and documents
set -euo pipefail

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
log()  { echo -e "${GREEN}[seed]${NC} $*"; }
warn() { echo -e "${YELLOW}[seed]${NC} $*"; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

API_URL="${API_URL:-http://localhost/api/v1}"

log "Seeding DocuFlow demo data..."
log "API URL: $API_URL"

register_user() {
    local email="$1" username="$2" fullname="$3" password="$4" department="$5"
    curl -sf -X POST "${API_URL}/auth/register" \
        -H "Content-Type: application/json" \
        -d "{\"email\":\"${email}\",\"username\":\"${username}\",\"full_name\":\"${fullname}\",\"password\":\"${password}\",\"department\":\"${department}\"}" \
        >/dev/null && log "  Registered: ${email}" || warn "  Already exists: ${email}"
}

log "Creating demo users..."
register_user "admin@docuflow.com"    "admin"    "Alice Admin"    "Admin@1234"    "IT"
register_user "approver@docuflow.com" "approver" "Bob Approver"  "Approver@1234" "Finance"
register_user "reviewer@docuflow.com" "reviewer" "Carol Reviewer" "Reviewer@1234" "Legal"
register_user "employee@docuflow.com" "employee" "Dave Employee"  "Employee@1234" "Operations"

log "Promoting admin user role..."
ADMIN_TOKEN=$(curl -sf -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"email":"admin@docuflow.com","password":"Admin@1234"}' | \
    python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null || echo "")

if [ -z "$ADMIN_TOKEN" ]; then
    warn "Could not get admin token — skipping role promotion and document seeding"
    warn "Make sure the backend is running: docker compose ps"
    exit 0
fi

# Promote admin
ADMIN_ID=$(curl -sf "${API_URL}/auth/me" -H "Authorization: Bearer ${ADMIN_TOKEN}" | \
    python3 -c "import sys,json; print(json.load(sys.stdin)['id'])" 2>/dev/null || echo "1")

curl -sf -X PATCH "${API_URL}/admin/users/${ADMIN_ID}" \
    -H "Authorization: Bearer ${ADMIN_TOKEN}" \
    -H "Content-Type: application/json" \
    -d '{"role":"admin"}' >/dev/null && log "  Admin role set"

# Promote approver and reviewer
for email_role in "approver@docuflow.com:approver" "reviewer@docuflow.com:reviewer"; do
    EMAIL="${email_role%%:*}"
    ROLE="${email_role##*:}"
    # Find user ID via admin list
    USER_ID=$(curl -sf "${API_URL}/admin/users" \
        -H "Authorization: Bearer ${ADMIN_TOKEN}" | \
        python3 -c "import sys,json; users=json.load(sys.stdin); uid=next((u['id'] for u in users if u['email']=='${EMAIL}'),None); print(uid)" 2>/dev/null || echo "")

    if [ -n "$USER_ID" ]; then
        curl -sf -X PATCH "${API_URL}/admin/users/${USER_ID}" \
            -H "Authorization: Bearer ${ADMIN_TOKEN}" \
            -H "Content-Type: application/json" \
            -d "{\"role\":\"${ROLE}\"}" >/dev/null && log "  Set ${EMAIL} to role: ${ROLE}"
    fi
done

log "Seeding complete!"
log "You can now log in at http://localhost"
log "  admin@docuflow.com     / Admin@1234"
log "  approver@docuflow.com  / Approver@1234"
log "  reviewer@docuflow.com  / Reviewer@1234"
log "  employee@docuflow.com  / Employee@1234"
