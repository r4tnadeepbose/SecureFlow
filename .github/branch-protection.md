# SecureFlow - Branch Protection Rules
# ============================================================================
# Configure these in GitHub: Settings → Branches → Branch protection rules
# Apply to: main, develop, release/*
# ============================================================================

## 1. Require a pull request before merging
- [x] Require a pull request before merging
- [x] Require approvals: **2** (one from @product-security, one from @secureflow/core-team)
- [x] Dismiss stale pull request approvals when new commits are pushed
- [x] Require review from Code Owners (see .github/CODEOWNERS)

## 2. Status checks required before merging
All of the following must pass:
- [x] `secret-scan` (GitLeaks in GitHub Action)
- [x] `sast` (Semgrep)
- [x] `sca` (Dependabot / Trivy dependency scan)
- [x] `iac-scan` (Checkov with checkov.yaml)
- [x] `container-scan` (Trivy image)
- [x] `dast` (OWASP ZAP)
- [x] `security-gate` (policy enforcement)
- [x] `build` / `test`

## 3. Enforce additional restrictions
- [x] Require conversation resolution before merging
- [x] Do not allow bypassing the above settings (admins included)
- [x] Restrict pushes: only @secureflow/platform can push directly to `main`
- [x] Lock branch: enabled for `main` when a release is in progress

## 4. RBAC (Role-Based Access Control) in GitHub
| Team / Role | GitHub Team | Permissions |
|-------------|-------------|-------------|
| Developers | @secureflow/core-team | Read + write to feature branches; PRs to main |
| Security | @product-security | Write to /security, /vault; mandatory approver |
| Platform | @secureflow/platform | Write to /.github/workflows, /terraform, /k8s |
| Admins | @secureflow/admins | Full admin (break-glass only) |

## 5. Mandatory review enforcement
Every PR touching `/application`, `/terraform`, `/k8s`, `/security`, or `/.github/workflows`
requires at least one approval from the corresponding CODEOWNERS team.
GitHub enforces this automatically via CODEOWNERS + branch protection.

## 6. How to apply via GitHub CLI (gh)
```bash
gh api repos/:owner/:repo/branches/main/protection \
  -X PUT \
  -f required_status_checks__strict=true \
  -f required_status_checks__contexts[]="secret-scan" \
  -f required_status_checks__contexts[]="sast" \
  -f required_status_checks__contexts[]="sca" \
  -f required_status_checks__contexts[]="iac-scan" \
  -f required_status_checks__contexts[]="container-scan" \
  -f required_status_checks__contexts[]="dast" \
  -f required_status_checks__contexts[]="security-gate" \
  -f required_pull_request_reviews__required_approving_review_count=2 \
  -f required_pull_request_reviews__dismiss_stale_reviews=true \
  -f required_pull_request_reviews__require_code_owner_reviews=true \
  -f enforce_admins=true \
  -f required_linear_history=false \
  -f allow_force_pushes=false \
  -f allow_deletions=false \
  -f block_creations=false
```

> Note: GitHub branch protection rules are configured in the GitHub UI or API,
> not stored as files in the repo. This document records the intended rule set.
