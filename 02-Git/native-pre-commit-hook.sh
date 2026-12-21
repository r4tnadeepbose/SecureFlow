#!/bin/bash
# ============================================================================
# SecureFlow - Native Git Pre-Commit Hook
# Location: .git/hooks/pre-commit
# Git executes this automatically before every commit.
# Exit 0 = commit allowed, Exit != 0 = commit blocked.
# ============================================================================

echo "🔍 Running native pre-commit hook..."

# Block if any staged diff contains the word "secret"
if git diff --cached | grep -i "secret"; then
  echo "❌ Secret detected in staged diff. Commit blocked."
  exit 1
fi

echo "✅ Commit passed native security checks."
exit 0
