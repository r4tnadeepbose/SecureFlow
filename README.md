# SecureFlow — Resume-Ready DevSecOps Security Pipeline

> A production-style DevSecOps platform that **automates the entire software
> delivery lifecycle while embedding security gates at every stage** — from
> code commit to cloud deployment. Built as a portfolio project for
> **Application Security (AppSec)** and **Security Engineering** roles.

[![GitHub Actions](https://img.shields.io/badge/CI/CD-GitHub%20Actions-2088FF)]()
[![SonarQube](https://img.shields.io/badge/SAST-SonarQube%20%2B%20Semgrep-4E9BCD)]()
[![Dependency-Check](https://img.shields.io/badge/SCA-Dependency--Check-blue)]()
[![Trivy](https://img.shields.io/badge/Container-Trivy-0066CC)]()
[![Checkov](https://img.shields.io/badge/IaC-Checkov-623CE4)]()
[![OWASP ZAP](https://img.shields.io/badge/DAST-OWASP%20ZAP-007ACC)]()
[![Vault](https://img.shields.io/badge/Secrets-HashiCorp%20Vault-000000)]()
[![Kubernetes](https://img.shields.io/badge/K8s-RBAC%20%2B%20NetPol-326CE5)]()
[![Prometheus](https://img.shields.io/badge/Monitoring-Prometheus%20%2B%20Grafana-F65314)]()

---

## 🎯 The Idea

A developer pushes code → GitHub Actions starts the pipeline → security tools
scan everything → vulnerable builds get **blocked** → approved builds deploy.

This is not just a CI/CD pipeline. It is a **security pipeline** — every stage
is a gate, and nothing promotes unless it passes policy.

---

## 📚 Course Alignment: DevSecOps Zero-to-Hero (7 Days)

This project is organized as 7 modules following the DevSecOps-Zero-to-Hero
curriculum:

| Module | Focus | Key Tools |
|--------|-------|-----------|
| `01-Introduction` | Mindset shift, shift-left, STRIDE threat modeling | OWASP Threat Dragon, PyTM |
| `02-Git` | .gitignore, pre-commit, Gitleaks, branch protection, RBAC, CODEOWNERS, Dependabot | Gitleaks, pre-commit |
| `03-IaC` | Checkov IaC scanning, Vault secret management | Checkov, Terraform, Vault |
| `04-Container-Security` | Non-root, .dockerignore, multi-stage, distroless, hardened runtime | Docker, Trivy, Hadolint |
| `05-Kubernetes` | Namespaces, RBAC, NetworkPolicy (Calico), Kyverno, Secrets, ESO | K8s, Kyverno, Vault, ESO |
| `06-Application-Security` | SAST, SCA, DAST on a vulnerable Python app | SonarQube, pip-audit/Trivy, OWASP ZAP |
| `07-DevSecOps-Pipeline` | Ultimate pipeline combining everything | GitHub Actions, Jenkins |

See the `README.md` inside each module for step-by-step guidance.

---

## 🏗️ Core Architecture (3-Tier)

```
┌─────────────┐      HTTPS      ┌──────────────┐      SQL        ┌─────────────┐
│   Tier 1    │ ◄─────────────► │   Tier 2     │ ◄─────────────► │   Tier 3    │
│  React      │                 │ FastAPI      │                 │ PostgreSQL  │
│  Frontend   │                 │ (Python)     │                 │ Database    │
│ (optional)  │                 │              │                 │             │
└─────────────┘                 └──────────────┘                 └─────────────┘
       │                                │
       ▼                                ▼
  (Nginx/ALB)                      Kubernetes Pod
                                   (non-root, read-only rootfs)
```

| Tier | Technology | Purpose |
|------|-----------|---------|
| Frontend | React | UI layer (optional) |
| Backend | Python FastAPI | API + business logic |
| Database | PostgreSQL | Persistent data |

---

## 🔐 Pipeline Stages (Security Gates)

| # | Stage | Tool | Gate Action |
|---|-------|------|-------------|
| 0 | Pre-commit | pre-commit + Gitleaks | **Block commit** |
| 1 | Secret scanning | Gitleaks | **Block build** |
| 2 | SAST | SonarQube + Semgrep | **Quality gate fails build** |
| 3 | SCA | Trivy FS + Dependency-Check | **Block on CVSS ≥ 7** |
| 4 | IaC | Checkov (checkov.yaml) | **Block IaC deploy** |
| 5 | Build + Push | Docker → Amazon ECR | — |
| 6 | Container scan | Trivy image | **Block deploy** |
| 7 | Deploy staging | Kubernetes (EKS) | — |
| 8 | DAST | OWASP ZAP | **Block prod release** |
| 9 | Security Gate | security_gate.py | **Block if any fail** |
| 10 | Deploy production | EKS + manual approval | **Manual approval only** |

---

## 📁 Repository Structure

```
SecureFlow/
├── 01-Introduction/          # Day 1: Mindset, shift-left, STRIDE threat model
├── 02-Git/                   # Day 2: .gitignore, pre-commit, Gitleaks, CODEOWNERS, Dependabot
├── 03-IaC/                   # Day 3: Checkov, Terraform (insecure + secure), Vault
├── 04-Container-Security/    # Day 4: Docker hardening (insecure → non-root → distroless)
├── 05-Kubernetes/            # Day 5: K8s namespaces, RBAC, NetworkPolicy, Kyverno, Secrets, ESO
├── 06-Application-Security/  # Day 6: Vulnerable Flask app, SonarQube, pip-audit, ZAP
├── 07-DevSecOps-Pipeline/    # Day 7: Ultimate GitHub Actions + Jenkins pipeline
├── scripts/                  # security_gate.py, scan-secrets.py, secrets-manager.py, remediation-ai.py
├── security/                 # semgrep rules, zap config, security-policy.yml
├── docker/                   # Production Dockerfile (distroless, non-root)
├── k8s/                      # Production K8s manifests (Prometheus, Grafana, app, DB)
├── monitoring/               # Prometheus + Grafana configs
├── .github/workflows/        # (mirror of 07-DevSecOps-Pipeline workflows)
├── .gitignore
├── .gitleaks.toml
├── Makefile
├── Jenkinsfile
└── README.md
```

---

## 🛡️ Security Controls (AppSec Portfolio Checklist)

| Control | Implementation |
|---------|----------------|
| Pre-commit secret blocking | `.pre-commit-config.yaml` + native hook |
| Gitleaks (CI + pre-commit) | `.gitleaks.toml` + `secret-scan` job |
| Branch protection | `02-Git/README.md` (apply via GitHub UI/API) |
| Mandatory review / CODEOWNERS | `02-Git/CODEOWNERS` |
| RBAC (K8s + GitHub teams) | `05-Kubernetes/role.yaml`, `rolebinding.yaml` |
| SAST quality gate | SonarQube + Semgrep |
| SCA | Trivy FS + Dependency-Check (CVSS ≥ 7 fail) |
| IaC scanning | Checkov with `checkov.yaml` |
| Container image | Non-root distroless Dockerfile + Trivy image |
| Registry | Amazon ECR (OIDC, no long-lived credentials) |
| DAST | OWASP ZAP against staging |
| Security gate | `scripts/security_gate.py` |
| Secrets management | HashiCorp Vault + Vault agent injector + AWS Secrets Manager |
| Monitoring | Prometheus + Grafana |
| Admission control | Validating webhook (`failurePolicy: Fail`) |
| NetworkPolicy | Default-deny egress, Calico-compatible |
| Resource quota | DoS / resource exhaustion protection |

---

## 🚀 Quick Start

### 1. Clone
```bash
git clone https://github.com/<your-org>/SecureFlow.git
cd SecureFlow
```

### 2. Install tooling (shift-left)
```bash
make install          # Python deps + semgrep + checkov + pre-commit
pre-commit install    # commit-blocking hook
```

### 3. Local secret scan
```bash
make scan-secrets          # blocks if credentials found
```

### 4. Run SAST / SCA / IaC
```bash
make scan-sast      # Semgrep
make scan-sca       # Trivy FS
make scan-iac       # Checkov (checkov.yaml)
```

### 5. Local staging + DAST
```bash
docker-compose up -d
make scan-dast
docker-compose down
```

### 6. Security gate
```bash
make gate           # evaluates all reports against security-policy.yml
```

---

## 🧪 Demo Scenarios (verify the pipeline blocks bad changes)

> ⚠️ Intentional lab vulnerabilities only. Never use in production.

| Scenario | What you do | Expected result |
|----------|-------------|-----------------|
| Exposed API key | Add `AWS_SECRET_KEY` to `app.py` | Pre-commit **blocks commit**; Gitleaks **fails CI** |
| Insecure Terraform | `acl = "public-read"` on S3 | Checkov **flags** CKV_AWS_20/21, IaC stage **blocks** |
| Hardcoded DB password | Plaintext password in TF or code | Secret scanner **blocks**; Checkov/Gitleaks **flag** |
| Web vulnerability | XSS / eval endpoint | OWASP ZAP **detects** in staging, DAST **blocks prod** |
| Outdated dependency | `flask==1.0` | Trivy/Dependabot **flags** CVE, SCA stage **blocks** |

---

## 🔐 Secrets Management (Vault + AWS Secrets Manager)

- **HashiCorp Vault** (`03-IaC/vault/config.hcl`): single source of truth for secrets.
- **Vault in Kubernetes** (`05-Kubernetes/vault-deployment.yaml`): dev server for learning.
- **External Secrets Operator** (`05-Kubernetes/external-secret.yaml`): Git-safe secret sync from Vault to K8s.
- **AWS Secrets Manager** (`scripts/secrets-manager.py`): `get`/`put` runtime secrets via IAM role/OIDC.

---

## 📊 Monitoring (Prometheus + Grafana)

- `k8s/prometheus.yaml` — Prometheus deployment + service.
- `k8s/grafana.yaml` — Grafana deployment + service.
- `monitoring/prometheus/prometheus.yml` — scrape config.
- `monitoring/grafana/datasource.yml` — Grafana datasource.

---

## 🔐 Branch Protection & RBAC (GitHub)

Configure in **Settings → Branches → Branch protection rules** (see `02-Git/README.md`):

- Require PR + 2 approvals (one from `@product-security`)
- Require Code Owner review (`.github/CODEOWNERS`)
- Required status checks: `secret-scan`, `sonar`, `sca`, `iac-scan`, `container-scan`, `dast`, `security-gate`
- Restrict pushes to `main`; admins cannot bypass

---

## 📄 License

MIT. Built as a flagship AppSec / Security Engineering portfolio project.
