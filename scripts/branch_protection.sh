#!/usr/bin/env bash
# Uso: ./scripts/branch_protection.sh usuario/repositorio
# Requiere GitHub CLI autenticado (gh auth login). En repos privados necesita plan que lo permita.
set -euo pipefail
REPO="$1"
gh api -X PUT "repos/${REPO}/branches/main/protection" --input - <<JSON
{
  "required_status_checks": {"strict": true, "contexts": ["test", "audit", "security", "sonar"]},
  "enforce_admins": true,
  "required_pull_request_reviews": {"required_approving_review_count": 1},
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON
echo "Branch protection aplicada en main"
