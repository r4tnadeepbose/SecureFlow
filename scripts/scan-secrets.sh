#!/usr/bin/env bash
# ============================================================================
# SecureFlow - Bash secret scanner (look for password, secret tokens, scanning repos)
# ============================================================================
# Usage: ./scripts/scan-secrets.sh [folder]
set -euo pipefail

TARGET="${1:-.}"
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

echo "------------------------------------------------------------"
echo " SecureFlow Bash Secret Scanner"
echo " Target: $TARGET"
echo "------------------------------------------------------------"

# Combine patterns into one extended-regex alternation
PATTERN='AKIA[0-9A-Z]{16}|sk_(live|test)_[0-9a-zA-Z]{24,}|gh[pousr]_[0-9a-zA-Z]{36,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|id_rsa|\.env\b|(?i)(password|passwd|pwd|secret|api[_-]?key|token)\s*[:=]\s*["'\'' ]*\S{6,}'

COUNT=0
while IFS= read -r -d '' FILE; do
  if grep -nEi "$PATTERN" "$FILE" >/dev/null 2>&1; then
    echo "${RED}[FOUND]${NC} $FILE"
    grep -nEi "$PATTERN" "$FILE" | sed "s/^/   /"
    COUNT=$((COUNT + 1))
  fi
done < <(find "$TARGET" -type f -print0 | grep -z -v -E '\.(git|pyc|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot|zip|tar|gz|pdf|docx?|xlsx?|pptx?|bin|exe|dll|so|class)')

echo ""
echo "------------------------------------------------------------"
echo "Total files with potential secrets: $COUNT"
if [ "$COUNT" -gt 0 ]; then
  echo "${RED}SECRETS DETECTED - remove them before pushing.${NC}"
  exit 1
else
  echo "${GREEN}No secrets detected.${NC}"
  exit 0
fi
