#!/usr/bin/env bash
# ============================================================================
# SecureFlow - Pre-commit secret scanner (BLOCKS commit if secrets found)
# ============================================================================
# Scans staged files for:
#   - AWS access keys / secret keys
#   - Stripe / GitHub / generic API tokens
#   - Passwords / database credentials
#   - Private keys (id_rsa)
#   - .env files
# Exits non-zero to BLOCK the commit when a secret is detected.

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

FOUND_SECRET=0
PATTERNS=(
  'AKIA[0-9A-Z]{16}'                 # AWS access key ID
  '(?i)aws[_-]?secret[_-]?access[_-]?key'  # AWS secret key label
  'sk_(live|test)_[0-9a-zA-Z]{24,}'  # Stripe secret key
  'gh[pousr]_[0-9a-zA-Z]{36,}'       # GitHub token
  '(?i)(password|passwd|pwd|secret|api[_-]?key|token)["'\''\\s]*[:=]["'\''\\s]*\S{6,}'  # generic secrets
  '-----BEGIN [A-Z ]*PRIVATE KEY-----'  # private key blocks
  'id_rsa'                           # ssh private key filename
  '\.env\b'                          # dotenv files
)

echo "------------------------------------------------------------"
echo " SecureFlow pre-commit secret scan"
echo "------------------------------------------------------------"

# Get list of staged files
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM)

if [ -z "$STAGED_FILES" ]; then
  echo "${GREEN}[OK]${NC} No staged files to scan."
  exit 0
fi

for FILE in $STAGED_FILES; do
  # Skip deleted files
  [ -f "$FILE" ] || continue

  for PATTERN in "${PATTERNS[@]}"; do
    if grep -nEi "$PATTERN" "$FILE" >/dev/null 2>&1; then
      echo "${RED}[BLOCK]${NC} Potential secret/hardcoded credential found in: $FILE"
      echo "         Pattern matched: $PATTERN"
      echo "         Remove the secret, use environment variables or Vault, then retry."
      FOUND_SECRET=1
    fi
  done
done

if [ "$FOUND_SECRET" -eq 1 ]; then
  echo ""
  echo "${RED}COMMIT BLOCKED: Secrets or credentials detected.${NC}"
  echo "Please remove hardcoded secrets before committing."
  echo "Tip: move secrets to .env (gitignored), Vault, or a secrets manager."
  exit 1
fi

echo "${GREEN}[OK]${NC} No secrets detected. Commit allowed."
exit 0
