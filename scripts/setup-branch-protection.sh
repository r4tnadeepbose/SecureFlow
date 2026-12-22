#!/usr/bin/env bash
# Apply SecureFlow branch protection as code (classic branch protection API).
#
# Usage:
#   scripts/setup-branch-protection.sh [owner/repo] [branch]
#
# Requirements: curl, git, and a GitHub token (GITHUB_TOKEN or GH_TOKEN env
# var, or any stored git credential for github.com).
#
# This script reproduces the ruleset recorded in .github/branch-protection.md
# (require PR + 2 approvals + dismiss stale reviews, required status checks,
# no force pushes / deletions / creations, admins included).

set -euo pipefail

REPO="${1:-}"
BRANCH="${2:-main}"

if [ -z "$REPO" ]; then
  REPO="$(git remote get-url origin)"
  REPO="${REPO#https://github.com/}"
  REPO="${REPO%.git}"
fi

TOKEN="${GITHUB_TOKEN:-${GH_TOKEN:-}}"
if [ -z "$TOKEN" ]; then
  TOKEN="$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill | sed -n 's/^password=//p')"
fi

AUTH_ARGS=(-H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" -X PUT)
BODY_ARGS=(
  -f "required_status_checks[strict]=true"
  -f "required_status_checks[contexts][]=secret-scan"
  -f "required_status_checks[contexts][]=sast"
  -f "required_status_checks[contexts][]=sca"
  -f "required_status_checks[contexts][]=iac-scan"
  -f "required_status_checks[contexts][]=container-scan"
  -f "required_status_checks[contexts][]=dast"
  -f "required_status_checks[contexts][]=security-gate"
  -f "required_status_checks[contexts][]=build"
  -f "required_status_checks[contexts][]=test"
  -f "required_pull_request_reviews[required_approving_review_count]=2"
  -f "required_pull_request_reviews[dismiss_stale_reviews]=true"
  -f "required_pull_request_reviews[require_code_owner_reviews]=true"
  -f "restrictions={}"
  -f "enforce_admins=true"
  -f "required_linear_history=false"
  -f "allow_force_pushes=false"
  -f "allow_deletions=false"
  -f "block_creations=false"
)

# shellcheck disable=SC2068
curl -sS -f -X PUT "${AUTH_ARGS[@]}" "${BODY_ARGS[@]}" \
  "https://api.github.com/repos/${REPO}/branches/${BRANCH}/protection"

echo
echo "Branch protection applied to ${REPO} / ${BRANCH}"
