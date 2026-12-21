# SecureFlow — DevSecOps Security Pipeline

## What is this?

SecureFlow is a production-style DevSecOps security pipeline for a 3-tier web application (React frontend, FastAPI backend, PostgreSQL database). It automatically scans code, dependencies, infrastructure, containers, and running applications at every stage of the SDLC and blocks vulnerable builds before they reach production.

## Five Problems It Solves

| Problem | Solution | Tool |
|---------|----------|------|
| Exposed secrets | Detects hardcoded API keys, passwords, tokens before they enter the repo | Gitleaks + pre-commit |
| Insecure code | Identifies SQL injection, XSS, eval(), dangerous patterns in source code | Semgrep SAST |
| Vulnerable dependencies | Flags known CVEs in third-party libraries | Trivy SCA + Dependabot |
| Misconfigured infrastructure | Catches public S3 buckets, wildcard IAM, open security groups | Checkov |
| Runtime exploits | Detects XSS, SQL injection, missing security headers in live app | OWASP ZAP DAST |

## The Workflow

```mermaid
flowchart TD
    %% Developer Phase
    A[Developer writes code] --> B[Commit to GitHub]
    B --> C[Pre-commit hook: Gitleaks secret scan]
    C -->|Secret found| D[❌ COMMIT BLOCKED<br/>Remove secret & retry]
    C -->|No secret| E[Push to GitHub]

    %% CI Pipeline
    E --> F[GitHub Actions / Jenkins starts pipeline]
    F --> G[Gitleaks: Repository secret scan]
    G -->|Secret found| H[❌ BUILD BLOCKED<br/>Developer notified]
    G -->|Clean| I[Semgrep: SAST scan]

    I -->|Vulnerability found| J[❌ BUILD BLOCKED<br/>SQLi / XSS / eval()]
    I -->|Clean| K[Trivy: SCA dependency scan]

    K -->|CVE found| L[❌ BUILD BLOCKED<br/>Vulnerable dependency]
    K -->|Clean| M[Checkov: IaC / Terraform scan]

    M -->|Misconfiguration| N[❌ BUILD BLOCKED<br/>Public S3 / Wildcard IAM / Open SG]
    M -->|Clean| O[Maven Build: validate → compile → test → package → install → deploy]
    O --> P[Build Docker Image]

    O --> Q[Trivy: Container image scan]
    Q -->|Vulnerable image| R[❌ BUILD BLOCKED<br/>Unsafe container image]
    Q -->|Clean| S[Deploy to Staging Kubernetes]

    S --> T[OWASP ZAP: DAST against live app]
    T -->|Vulnerability found| U[❌ PRODUCTION BLOCKED<br/>Runtime exploit detected]
    T -->|Clean| V[Security Gate Evaluation]

    V -->|Any stage failed| W[❌ DEPLOYMENT BLOCKED<br/>Security policy violation]
    V -->|All stages pass| X[✅ Production Deployment<br/>Manual approval required]

    %% Monitoring
    X --> Y[Prometheus: Metrics collection]
    Y --> Z[Grafana: Security & uptime dashboard]

    %% Styling
    classDef blocked fill:#ffcccc,stroke:#ff0000,stroke-width:2px,color:#000000
    classDef pass fill:#ccffcc,stroke:#00aa00,stroke-width:2px,color:#000000
    classDef process fill:#ccccff,stroke:#0000ff,stroke-width:1px,color:#000000

    class D,H,J,L,N,Q,R,U,W blocked
    class X,Y,Z pass
    class A,B,C,E,F,G,I,K,M,O,P,S,T,V process
```

### What Happens at Each Gate

| Scenario | Result | Action |
|----------|--------|--------|
| Developer commits a secret | ❌ Blocked | Commit rejected locally by pre-commit + Gitleaks |
| Secret found in CI | ❌ Blocked | Build fails, developer notified |
| SAST finds SQL injection / eval() | ❌ Blocked | Build fails, PR comment with remediation |
| Dependency has CVE | ❌ Blocked | Build fails, upgrade package required |
| Terraform has public S3 / wildcard IAM | ❌ Blocked | IaC scan fails, infrastructure not deployed |
| Maven build fails (compile/test/PMD) | ❌ Blocked | Build stops at failing phase |
| Container image has CVE | ❌ Blocked | Image not pushed to registry |
| ZAP finds runtime exploit | ❌ Blocked | Production release blocked |
| All stages pass | ✅ Deploy | Production deployment after manual approval |

## Tools in the Pipeline

| Category | Tool | Purpose |
|----------|------|---------|
| **Version Control** | Git + GitHub | Source code, branch protection, CODEOWNERS |
| **Secret Scanning** | Gitleaks | Block hardcoded keys/tokens |
| **Pre-Commit** | pre-commit + gitleaks | Shift-left: block before commit |
| **Build Tool** | Maven | validate → compile → test → package → install → deploy |
| **Code Analysis** | PMD | Source code analysis (best practices, security) |
| **SAST** | Semgrep + SonarQube | Code quality + insecure patterns |
| **SCA** | Trivy FS + Dependabot | Known CVEs in dependencies |
| **IaC** | Checkov | Terraform misconfigurations |
| **Container** | Docker + Trivy image | Non-root, distroless, image CVEs |
| **Registry** | Amazon ECR / Docker Hub | OIDC-based push |
| **Orchestration** | Kubernetes (EKS) | Deployment platform |
| **K8s Security** | RBAC, NetworkPolicy, Kyverno | Least privilege, zero-trust, policy-as-code |
| **Secrets** | HashiCorp Vault + ESO | Dynamic creds, Git-safe secrets |
| **DAST** | OWASP ZAP | Runtime exploits |
| **Monitoring** | Prometheus + Grafana | Shield-right observability |
| **CI/CD** | GitHub Actions + Jenkins | Pipeline orchestration |

## Maven Build Lifecycle

SecureFlow uses Maven for Java builds with these phases:

1. **validate** — Check project structure, run PMD code analysis
2. **compile** — Compile source code
3. **test** — Run unit tests (JUnit 5)
4. **package** — Package into JAR
5. **install** — Install to local repository
6. **deploy** — Deploy to remote repository

## Jenkins Pipeline

The Jenkinsfile implements all 19 stages including Git checkout, Maven lifecycle, security scans, Docker build, staging deploy, ZAP DAST, security gate, and manual production approval. Runs on distributed agents with Jenkins security (RBAC, credentials binding, CSRF protection).

## Kubernetes Security

- **Namespaces**: `secureflow-staging`, `secureflow-monitoring`
- **RBAC**: Least-privilege ServiceAccount, Role, RoleBinding
- **NetworkPolicy**: Default-deny egress, Calico-compatible
- **ResourceQuota**: Pods, CPU, memory limits
- **Admission Controller**: Validating webhook, `failurePolicy: Fail`
- **CRD**: `SecureFlowPolicy` custom resource
- **Pod Security**: Non-root, read-only rootfs, dropped capabilities

## Secrets Management

- **HashiCorp Vault**: Single source of truth, dynamic credentials
- **Vault Agent Injector**: Kubernetes sidecar for secret injection
- **External Secrets Operator**: Git-safe secret sync from Vault to K8s
- **AWS Secrets Manager**: Runtime secrets via IAM role/OIDC

## Monitoring (Prometheus + Grafana)

| Component | Purpose | Port |
|-----------|---------|------|
| Prometheus | TSDB, scraping, rule evaluation | 9090 |
| Node Exporter | System metrics (CPU, memory, disk, network) | 9100 |
| cAdvisor | Container metrics | 8080 |
| Push Gateway | Ephemeral job metrics | 9091 |
| Alertmanager | Alert routing, notifications | 9093 |
| Grafana | Visualization dashboard | 3000 |
| Postgres Exporter | SQL database metrics | 9187 |

Prometheus scrapes targets, stores in TSDB, evaluates alert rules, and sends alerts via Alertmanager. Grafana connects to Prometheus as data source for dashboards.

## Quick Start

### 1. Clone
```bash
git clone https://github.com/r4tnadeepbose/SecureFlow.git
cd SecureFlow
```

### 2. Run security scans locally
```powershell
.\scripts\run-scans.ps1 all
```

### 3. Run Jenkins locally (for interviews)
```powershell
docker-compose -f docker-compose.jenkins.yml up -d
# Open http://localhost:8080
```

### 4. Run monitoring stack
```powershell
docker-compose -f docker-compose.monitoring.yml up -d
# Open http://localhost:3000 (Grafana, admin/admin)
# Open http://localhost:9090 (Prometheus)
```

## Demo Scenarios

| Scenario | What you do | Expected result |
|----------|-------------|-----------------|
| Exposed API key | Add `AWS_SECRET_KEY` to code | Pre-commit blocks commit; Gitleaks fails CI |
| Insecure Terraform | `acl = "public-read"` on S3 | Checkov flags CKV_AWS_20/21, IaC stage blocks |
| Hardcoded DB password | Plaintext password in code | Secret scanner blocks; Gitleaks flags |
| Web vulnerability | XSS / eval endpoint | OWASP ZAP detects in staging, DAST blocks prod |
| Outdated dependency | `flask==1.0` | Trivy/Dependabot flags CVE, SCA stage blocks |

## Reference

This project follows the **DevSecOps-Zero-to-Hero** curriculum by **Abhishek Veeramalla (iam-veeramalla)**.

- **Course:** DevSecOps-Zero-to-Hero — Learn DevSecOps in a week  
- **Video:** https://youtu.be/g85PQvDI8Cc  
- **Reference repository:** https://github.com/iam-veeramalla/DevSecOps-Zero-to-Hero  
- **Inspired by:** OWASP DevSecOps Guideline

Built by **Ratnadeep Bose** as a portfolio project for Application Security and Security Engineering roles.
