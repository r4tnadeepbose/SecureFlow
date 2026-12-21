# SecureFlow — DevSecOps Security Pipeline

## What is this?
SecureFlow is a production-style DevSecOps security pipeline for a 3-tier web application (React frontend, FastAPI backend, PostgreSQL database). It automatically scans code, dependencies, infrastructure, containers, and running applications at every stage of the SDLC and blocks vulnerable builds before they reach production.

## Five Problems It Solves
1. **Exposed secrets** — Detects hardcoded API keys, passwords, and tokens before they enter the repository (Gitleaks + pre-commit hooks).
2. **Insecure code** — Identifies SQL injection, XSS, and dangerous coding patterns in source code (Semgrep SAST).
3. **Vulnerable dependencies** — Flags known CVEs in third-party libraries and open-source packages (Trivy SCA).
4. **Misconfigured infrastructure** — Catches public S3 buckets, wildcard IAM policies, and open security groups before deployment (Checkov IaC scanning).
5. **Runtime exploits** — Detects XSS, SQL injection, missing security headers, and other live application vulnerabilities (OWASP ZAP DAST).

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

    I -->|Vulnerability found| J[❌ BUILD BLOCKED<br/>SQLi / XSS / insecure code]
    I -->|Clean| K[Trivy: SCA dependency scan]

    K -->|CVE found| L[❌ BUILD BLOCKED<br/>Vulnerable dependency]
    K -->|Clean| M[Checkov: IaC / Terraform scan]

    M -->|Misconfiguration| N[❌ BUILD BLOCKED<br/>Public S3 / Wildcard IAM / Open SG]
    M -->|Clean| O[Build Docker Image]

    O --> P[Trivy: Container image scan]
    P -->|Vulnerable image| Q[❌ BUILD BLOCKED<br/>Unsafe container image]
    P -->|Clean| R[Deploy to Staging Kubernetes]

    R --> S[OWASP ZAP: DAST against live app]
    S -->|Vulnerability found| T[❌ PRODUCTION BLOCKED<br/>Runtime exploit detected]
    S -->|Clean| U[Security Gate Evaluation]

    U -->|Any stage failed| V[❌ DEPLOYMENT BLOCKED<br/>Security policy violation]
    U -->|All stages pass| W[✅ Production Deployment<br/>Manual approval required]

    %% Monitoring
    W --> X[Prometheus: Metrics collection]
    X --> Y[Grafana: Security & uptime dashboard]

    %% Styling
    classDef blocked fill:#ffcccc,stroke:#ff0000,stroke-width:2px,color:#000000
    classDef pass fill:#ccffcc,stroke:#00aa00,stroke-width:2px,color:#000000
    classDef process fill:#ccccff,stroke:#0000ff,stroke-width:1px,color:#000000

    class D,H,J,L,N,Q,T,V blocked
    class W,X,Y pass
    class A,B,C,E,F,G,I,K,M,O,P,R,S,U process
```

### What Happens at Each Gate

| Scenario | Result | Action |
|----------|--------|--------|
| Developer commits a secret | ❌ Blocked | Commit rejected locally by pre-commit + Gitleaks |
| Secret found in CI | ❌ Blocked | Build fails, developer notified via Slack/email |
| SAST finds SQL injection | ❌ Blocked | Build fails, PR comment with remediation |
| Dependency has CVE | ❌ Blocked | Build fails, upgrade package required |
| Terraform has public S3 | ❌ Blocked | IaC scan fails, infrastructure not deployed |
| Container image has CVE | ❌ Blocked | Image not pushed to registry |
| ZAP finds runtime exploit | ❌ Blocked | Production release blocked |
| All stages pass | ✅ Deploy | Production deployment after manual approval |

## What I Have Learned
- How to integrate security tools into a CI/CD pipeline without slowing down development.
- How to enforce automated security gates that block vulnerable deployments.
- How to scan secrets, source code, dependencies, infrastructure, containers, and running applications.
- How to configure branch protection, CODEOWNERS, and mandatory reviews for secure collaboration.
- How to manage secrets using HashiCorp Vault instead of hardcoded credentials.

## My Approach to Security
**Shift left.** Security is not a final checkpoint — it is built into every commit, every build, and every deployment. I enforce policy as code, automate detection at every SDLC stage, and treat vulnerable builds as blocked by default. Secrets never enter version control. Infrastructure is scanned before it is deployed. Applications are tested in staging before production release.

---

### Reference
This project follows the **DevSecOps-Zero-to-Hero** curriculum by **Abhishek Veeramalla (iam-veeramalla)**.

- **Course:** DevSecOps-Zero-to-Hero — Learn DevSecOps in a week  
- **Video:** https://youtu.be/g85PQvDI8Cc  
- **Reference repository:** https://github.com/iam-veeramalla/DevSecOps-Zero-to-Hero  
- **Inspired by:** OWASP DevSecOps Guideline

Built by **Ratnadeep Bose** as a portfolio project for Application Security and Security Engineering roles.
