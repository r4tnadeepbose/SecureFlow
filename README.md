# SecureFlow — DevSecOps Security Pipeline

## What is this?

SecureFlow is a DevSecOps portfolio project built around a small demo app (minimal React UI, FastAPI API, PostgreSQL). It demonstrates how security checks can be integrated across the SDLC: pre-commit secret scanning, CI security scans, policy-based gating, container/IaC scanning, and an OWASP ZAP baseline (passive) scan against a running staging app.

This repo is a **working demo + reference implementation** (not a production-deployed system). The goal is to show enforceable security controls with real scan output and clear pass/fail decisions.

## Five Problems It Solves

| Problem | Control | Tool |
|---------|---------|------|
| Exposed secrets | Blocks commits locally and scans again in CI (local hook can be bypassed; CI cannot) | Gitleaks + pre-commit |
| Insecure code patterns | Flags SQLi/eval/XSS-style patterns in Python code | Semgrep (custom rules) |
| Vulnerable dependencies | Detects known CVEs in dependencies/filesystem packages | Trivy FS |
| Misconfigured infrastructure | Detects risky Terraform settings (public S3, wildcard IAM, open SG, etc.) | Checkov |
| Runtime web risks | Passive baseline scan against a running staging app (not full active DAST) | OWASP ZAP Baseline |

## DevOps Workflow (Tools Covered)

| Stage | Tool(s) | Where in this repo |
|---|---|---|
| Version control & branching | Git, GitHub | `.gitignore`, `.github/workflows/`, `CODEOWNERS`, `docs/evidence/` PR screenshots |
| CI/CD automation | Jenkins, GitHub Actions | `Jenkinsfile`, `.github/workflows/ci-security.yml` |
| Build & test | Maven, Java (JDK), PMD | `pom.xml`, `src/main/java`, `src/test/java` (`mvn -B test`) |
| Code/dependency/IaC/container scanning | Gitleaks, Semgrep, Trivy, Checkov | `scripts/security_gate.py`, `security/policies/`, `security/semgrep/` |
| Containerization | Docker | `docker/Dockerfile`, `docker-compose.yml` |
| SBOM + supply chain | Trivy (CycloneDX SBOM), Cosign (keyless signing) | CI job `SBOM + Image Scan + Sign` (artifacts: `sbom.cdx.json`, `sbom.cdx.bundle`) |
| Infrastructure as Code | Terraform | `terraform/main.tf` (clean baseline), `demo/fixtures/terraform-insecure.tf` (demo) |
| Monitoring & observability (reference) | Prometheus, Grafana | `monitoring/prometheus/`, `monitoring/grafana/`, `docker-compose.monitoring.yml` |

**Flow:** code/branch → PR/CI trigger → build+test (Maven/Java) + security scans → gate decision → container build/scan → staging deploy + ZAP baseline → manual approval → deploy (demo placeholder). Prometheus/Grafana configs are included as reference monitoring setup.

## Architecture (What runs where)

| Component | Role |
|---|---|
| **GitHub Actions** (`.github/workflows/ci-security.yml`) | Primary automated security CI for push/PR (no AWS required): Gitleaks, Semgrep, Trivy FS, Checkov, Security Gate. |
| **Jenkins** (`Jenkinsfile`) | Full CI/CD orchestrator demo: Maven lifecycle + security scans + image build/scan + staging deploy + ZAP + manual approval. |
| **Security Gate** (`scripts/security_gate.py`) | Single policy decision point. Reads scanner JSON reports, applies `security/policies/security-policy.yml`, fails closed on missing reports / evaluation errors. |
| **Local runner** (`scripts/run-scans.ps1`) | Windows-friendly local scans (no Jenkins/Docker required for basic scans). |

**Scan scope (clean vs demo):** CI blocking scans target `application/` and `terraform/` (clean paths). Intentionally vulnerable demos are kept in `demo/fixtures/` for evidence/training.

## Workflow

```mermaid
flowchart TD
    A[Developer writes code] --> B[Pre-commit: Gitleaks]
    B -->|Secret found| X1[COMMIT BLOCKED]
    B -->|Clean| C[Push / PR]
    C --> D[CI: Gitleaks]
    D -->|Finding| X2[BUILD BLOCKED]
    D -->|Pass| E[SAST: Semgrep]
    E -->|Finding| X3[BUILD BLOCKED]
    E -->|Pass| F[SCA: Trivy FS]
    F -->|Finding| X4[BUILD BLOCKED]
    F -->|Pass| G[IaC: Checkov]
    G -->|Finding| X5[BUILD BLOCKED]
    G -->|Pass| H[Security Gate]
    H -->|Fail| X6[DEPLOYMENT BLOCKED]
    H -->|Pass| I[Build image + Trivy image scan]
    I -->|Finding| X7[BUILD BLOCKED]
    I -->|Pass| J[Deploy staging + ZAP baseline]
    J -->|Finding| X8[RELEASE BLOCKED]
    J -->|Pass| K[Manual approval]
    K --> L[Target deployment step]

    classDef blocked fill:#ffcccc,stroke:#cc0000,color:#000;
    classDef ok fill:#ccffcc,stroke:#008800,color:#000;
    classDef proc fill:#e8f0ff,stroke:#3366cc,color:#000;
    class X1,X2,X3,X4,X5,X6,X7,X8 blocked;
    class L ok;
    class A,B,C,D,E,F,G,H,I,J,K proc;
```

## Security Gate Behavior

- Policy file: `security/policies/security-policy.yml`
- Gate engine: `scripts/security_gate.py`
- **Fail-closed:** if an enabled scanner report is missing or cannot be evaluated, the gate fails.
- **Manifest binding:** CI generates `reports/manifest.json` (build, commit SHA, policy SHA256); gate can require/validate it (`--manifest ... --require-manifest`) to reject stale/mismatched reports.
- **Exception enforcement:** approved exceptions in `security/exceptions/exceptions.yml` must have owner/approver/justification/expiry; expired or invalid approved exceptions fail the gate (template entries are ignored).
- **Severity-based blocking:** e.g. any Gitleaks secret blocks; Semgrep ERROR blocks; Trivy HIGH/CRITICAL blocks; Checkov MEDIUM+ / high-risk checks block; ZAP medium/high blocks (per policy).
- **Exit codes:** `0` pass, `1` blocked, `2` config/tool error.

## Maven (Build Lifecycle Demo)

The primary app is Python/React. This repo also includes a minimal Java module (`src/main/java`, `pom.xml`) to demonstrate Maven lifecycle and reporting in Jenkins:

`validate -> compile -> test -> package` (+ PMD report).  
Run locally (if Maven is installed): `mvn -B test package`

## Quick Start (Local)

```powershell
# 1) Clone
git clone https://github.com/r4tnadeepbose/SecureFlow.git
cd SecureFlow

# 2) Run unit tests (gate logic)
python -m unittest discover -s tests -v

# 3) Run local security scans (Windows)
.\scripts\run-scans.ps1 all

# 4) Evaluate the security gate against reports
python scripts/security_gate.py --policy security/policies/security-policy.yml --reports reports --build local
```

Linux/macOS: `make test` and `make scan-all` (tools must be installed).

## Demo Scenarios (What to show)

| Scenario | Action | Expected result |
|---|---|---|
| Exposed secret | Commit a fake key / run Gitleaks | Blocked locally and/or in CI |
| SQL injection / eval | See `application/backend/app.py` patterns | Semgrep reports ERROR findings |
| Vulnerable dependency | Vulnerable packages in requirements | Trivy reports CVEs |
| Insecure Terraform | Public S3 / open SG / wildcard IAM | Checkov fails checks |
| DAST | Run ZAP baseline against staging app | ZAP report generated; gate evaluates risk |

## Evidence

### PR blocked by security check (real)

| Evidence |
|:--:|
| <img src="docs/evidence/pr-blocked-gitleaks-secret.png" alt="PR blocked by Gitleaks secret scan" width="720" /> |

*Proof: a PR containing an intentional secret was blocked — Gitleaks failed, downstream scans/gate were skipped, and merge was blocked by required review/checks.*

### Branch protection ruleset (real)

| Ruleset (1/2) |
|:--:|
| <img src="docs/evidence/branch-protection-ruleset-1.png" alt="Branch protection ruleset settings" width="720" /> |

| Ruleset (2/2) |
|:--:|
| <img src="docs/evidence/branch-protection-ruleset-2.png" alt="Branch protection required checks" width="720" /> |

*Proof: `main` is protected with PR requirements, status checks, and force-push/deletion restrictions.*

### Clean CI run passed (real)

| Clean PR checks |
|:--:|
| <img src="docs/evidence/pr-clean-ci-passed.png" alt="Clean CI run with all checks passed" width="720" /> |

*Proof: a clean PR passed Gate Unit Tests, Gitleaks, Semgrep, Checkov, Trivy FS, and the Security Gate.*

### Local gate evidence (real, sanitized)

- Blocked run summary: `docs/evidence/local-gate-blocked.txt`
- Blocked gate JSON: `docs/evidence/local-gate-blocked-summary.json`
- Passing gate run (clean fixtures): `docs/evidence/local-gate-pass.txt`
- Passing gate JSON: `docs/evidence/local-gate-pass-summary.json`

### ZAP baseline (passive DAST) evidence (real)

- Summary: `docs/evidence/zap-baseline-summary.json` (0 FAIL, 3 WARN, 65 PASS)
- Report: `docs/evidence/zap-baseline-report.html`

### K8s deployment proof (local kind)

- Manifest: `k8s/demo/kind-demo.yaml` (minimal namespace/deployment/service)
- Pods: `docs/evidence/k8s-kind-pods.txt`
- Service: `docs/evidence/k8s-kind-svc.txt`
- ZAP (against K8s-deployed app): `docs/evidence/zap-baseline-k8s-summary.json`, `docs/evidence/zap-baseline-k8s.html`

*Proof: built `secureflow-app:local`, deployed to a local `kind` cluster, verified pod/service health, then ran ZAP baseline against the port-forwarded service.*

Raw scanner JSON reports are generated locally in `reports/` (gitignored because they may contain sensitive demo strings).

**Lesson shown by the demo:** removing a leaked secret in a new commit is not enough if it remains in git history — rotate the secret and rewrite/clean history.

## Governance / Docs

- `CODEOWNERS` protects security-sensitive paths (gate, workflows, policy, IaC, Docker/K8s).
- `docs/threat-model.md` documents demo-scope threats and trust boundaries.
- `security/exceptions/exceptions.yml` is a time-bound suppression template (owner/approver/expiry).
- Branch protection / required checks must be enabled in GitHub repo settings (not enforceable by code alone).

## Known Limitations (Honest)

- Jenkins pipeline is provided as a runnable demo configuration; live Jenkins execution evidence should be captured when running it.
- GitHub Actions is configured for no-AWS security scanning (no cloud deploy). Jenkins includes deploy/DAST stages for a local/staging demo.
- The "production deployment" stage is a manual-approval placeholder; real deployment would target a controlled environment with approved credentials. No production environment is deployed by this repo.
- ZAP baseline is passive scanning only (spider + passive rules). Authenticated/active DAST requires app-specific scope/auth config and should never target production.
- Some infrastructure/K8s/Vault components remain reference configs; a minimal local `kind` deployment proof exists (`k8s/demo/kind-demo.yaml` + evidence), but this is not a production-grade cluster deployment.

## Reference

This project follows the **DevSecOps-Zero-to-Hero** curriculum by **Abhishek Veeramalla (iam-veeramalla)**.

- Video: https://youtu.be/g85PQvDI8Cc
- Reference repository: https://github.com/iam-veeramalla/DevSecOps-Zero-to-Hero
- Inspired by: OWASP DevSecOps Guideline

Built by **Ratnadeep Bose** as a portfolio project for Application Security / DevSecOps roles.

<!-- ci-proof -->
