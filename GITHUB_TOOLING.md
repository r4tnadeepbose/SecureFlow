# GitHub Tooling Configuration
# ===============================
# This document explains GitHub configuration for SecureFlow,
# including branch protection, CODEOWNERS, Dependabot, secrets, and Actions.

## 1. GitHub Repository Settings

### Branch Protection Rules
Configure in: **Settings → Branches → Add branch protection rule**

| Setting | Value |
|---------|-------|
| Branch name pattern | `main` |
| Require pull request | ✅ Enabled |
| Required approving reviews | 2 |
| Dismiss stale approvals | ✅ Enabled |
| Require code owner review | ✅ Enabled |
| Require status checks | `secret-scan`, `sast`, `sca`, `iac-scan`, `container-scan`, `dast`, `security-gate` |
| Require conversation resolution | ✅ Enabled |
| Restrict pushes | `security-lead`, `platform-team` |
| Do not allow bypassing | ✅ Enabled |

### Apply via GitHub CLI
```bash
gh api repos/r4tnadeepbose/SecureFlow/branches/main/protection \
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
  -f allow_force_pushes=false \
  -f allow_deletions=false
```

---

## 2. CODEOWNERS

File: `.github/CODEOWNERS`

```
/                                        @secureflow/core-team @product-security
/application/                            @secureflow/core-team @product-security
/security/                               @product-security @secureflow/security-lead
/terraform/                              @secureflow/platform @product-security
/k8s/                                    @secureflow/platform @product-security
/.github/workflows/                      @secureflow/platform
/Jenkinsfile                             @secureflow/platform
/vault/                                  @product-security
/scripts/                                @secureflow/core-team
```

### How CODEOWNERS Works
- When a PR touches files matching a pattern, the listed teams are automatically requested as reviewers
- Multiple owners: all must approve (or configured number)
- Patterns use gitignore-style syntax
- Last matching pattern wins

---

## 3. Dependabot

File: `.github/dependabot.yml`

```yaml
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/application"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 5
    reviewers:
      - "secureflow/core-team"
    labels:
      - "security"
      - "dependencies"
    commit-message:
      prefix: "deps"
    groups:
      security-updates:
        patterns:
          - "*"
        update-types:
          - "security"

  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 5
    reviewers:
      - "secureflow/platform"
```

### Enable Dependabot Alerts
1. **Settings → Security → Dependabot alerts** → Enable
2. **Settings → Security → Dependabot security updates** → Enable
3. Dependabot scans `requirements.txt` and `package.json` for known CVEs

---

## 4. GitHub Secrets & Variables

Configure in: **Settings → Secrets and variables → Actions**

### Repository Secrets
| Secret Name | Description | Example Value |
|-------------|-------------|---------------|
| `AWS_IAM_ROLE_ARN` | IAM role for AWS deployment | `arn:aws:iam::123456789:role/secureflow-deploy` |
| `AWS_REGION` | AWS region | `us-east-1` |
| `AWS_ACCOUNT_ID` | AWS account ID | `123456789012` |
| `SONAR_TOKEN` | SonarQube authentication token | `sqp_xxxxx` |
| `SONAR_HOST_URL` | SonarQube server URL | `https://sonar.secureflow.example` |
| `GITHUB_TOKEN` | GitHub API token (auto-provided) | `${{ secrets.GITHUB_TOKEN }}` |

### Repository Variables
| Variable Name | Description | Example Value |
|---------------|-------------|---------------|
| `IMAGE_NAME` | Docker image name | `secureflow-app` |
| `REGISTRY` | Container registry | `ghcr.io` |

---

## 5. GitHub Actions Configuration

File: `.github/workflows/ci-security.yml`

### Workflow Triggers
- **Push**: Triggers on push to `main`, `develop`, `feature/**`, `release/**`
- **Pull Request**: Triggers on PR to `main` or `develop`
- **Workflow Dispatch**: Manual trigger from GitHub UI

### Jobs Overview
1. `secret-scan` — Gitleaks secret detection
2. `sast` — Semgrep static analysis
3. `sca` — Trivy dependency scanning
4. `iac-scan` — Checkov Terraform scanning
5. `security-gate` — Policy enforcement gate

### View Workflow Runs
- **Actions tab**: `github.com/r4tnadeepbose/SecureFlow/actions`
- Each run shows: duration, status, artifacts, logs
- Click individual jobs for step-by-step output

---

## 6. GitHub Environments

Configure in: **Settings → Environments**

| Environment | Protection Rules | URL |
|-------------|-----------------|-----|
| `staging` | Required reviewers: `security-lead` | `https://staging.secureflow.example` |
| `production` | Required reviewers: `security-lead`, `product-security` | `https://app.secureflow.example` |

Environments ensure production deployment requires manual approval from authorized reviewers.

---

## 7. GitHub Security Features

| Feature | Configuration |
|---------|---------------|
| **Code Scanning** | CodeQL integration (optional addition to Semgrep) |
| **Secret Scanning** | GitHub native secret detection |
| **Dependabot Alerts** | Automatic CVE notifications |
| **Dependency Review** | PR dependency change analysis |
| **Security Advisories** | Private vulnerability reporting |
