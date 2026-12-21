# Day 7: The Grand Finale – Building the Ultimate Pipeline

## Focus

Bringing it all together and the DevSecOps Career Roadmap.

## The Ultimate Pipeline

```
git push GitHub
    │
    ▼
GitHub Actions starts (ci-security.yml)
    ├─► Pre-commit (informational)
    ├─► Gitleaks secret scan        → blocks if credentials found
    ├─► SonarQube SAST              → quality gate on critical/security
    ├─► Semgrep SAST                → insecure coding patterns
    ├─► Trivy FS SCA                → vulnerable dependencies
    ├─► Dependency-Check SCA        → CVSS ≥ 7 fails build
    ├─► Checkov IaC (checkov.yaml)  → public S3, wildcard IAM, open SG
    ├─► Build Docker image          → hardened non-root image
    ├─► Push to Amazon ECR          → OIDC, no long-lived keys
    ├─► Trivy image scan            → vulnerable OS packages
    ├─► Deploy to staging (K8s)     → RBAC, NetworkPolicy, quotas
    ├─► OWASP ZAP DAST              → runtime exploits
    ├─► Security Gate               → enforces policy, blocks on findings
    └─► Manual approval             → production deployment
```

## Tools Integrated (Full Stack)

| Category | Tool | Purpose |
|----------|------|---------|
| Version Control | Git + GitHub | Source code, branch protection, CODEOWNERS |
| Secret Scanning | Gitleaks | Block hardcoded keys/tokens |
| Pre-Commit | pre-commit + gitleaks | Shift-left: block before commit |
| SAST | SonarQube + Semgrep | Code quality + insecure patterns |
| SCA | Trivy FS + Dependency-Check | Known CVEs in dependencies |
| IaC | Checkov | Terraform misconfigurations |
| Container | Docker + Trivy image | Non-root, distroless, image CVEs |
| Registry | Amazon ECR | OIDC-based push |
| Orchestration | Kubernetes (EKS) | Deployment platform |
| K8s Security | RBAC, NetworkPolicy, Kyverno | Least privilege, zero-trust net, policy-as-code |
| Secrets | HashiCorp Vault + ESO | Dynamic creds, Git-safe secrets |
| DAST | OWASP ZAP | Runtime exploits |
| Monitoring | Prometheus + Grafana | Shield-right observability |
| Security Gate | security_gate.py | Policy enforcement |
| CI/CD | GitHub Actions + Jenkins | Pipeline orchestration |

## Career Roadmap

Refer: https://github.com/iam-veeramalla/Jerney

This project demonstrates the transition from a **VAPT analyst mindset** to a **Product Security Engineer / AppSec Engineer mindset**:

1. ✅ Integrate security into the engineering lifecycle (shift-left)
2. ✅ Automate vulnerability detection at every SDLC stage
3. ✅ Enforce security policies with automated gates
4. ✅ Give developers actionable feedback (PR comments, remediation AI)
5. ✅ Manage secrets without long-lived credentials (Vault)
6. ✅ Harden infrastructure and containers (Checkov, non-root, distroless)
7. ✅ Secure the cluster (K8s RBAC, NetworkPolicy, Admission Control)
8. ✅ Monitor in production (Prometheus, Grafana)

## Files

- `.github/workflows/ci-security.yml` — Ultimate GitHub Actions pipeline
- `.github/workflows/gitleaks.yml` — Standalone Gitleaks scan
- `.github/workflows/infra-create.yml` — Terraform + Vault OIDC deployment
- `Jenkinsfile` — Jenkins alternative (mirrors GitHub Actions)
- `scripts/security_gate.py` — Gate engine enforcing security-policy.yml

## Getting Started

1. Push this repo to GitHub
2. Configure repository secrets: `AWS_IAM_ROLE_ARN`, `AWS_REGION`, `AWS_ACCOUNT_ID`, `SONAR_TOKEN`, `SONAR_HOST_URL`
3. Enable GitHub Actions
4. Set up branch protection (require all status checks)
5. Install pre-commit locally: `pre-commit install`
6. Run the pipeline on every push/PR
