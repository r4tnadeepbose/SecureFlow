# Day 1: OWASP Threat Modeling

## OWASP Threat Dragon / PyTM

The OWASP DevSecOps Guideline recommends threat modeling before writing code. We used **STRIDE** (see `03-Threat-Modeling.md`) to identify threats for the 3-tier application.

## Data Flow Diagram (conceptual)

```
[Developer] --git push--> [GitHub] --webhook--> [GitHub Actions]
                                                       │
                    ┌──────────────────────────────────┴──────────────────────────────────┐
                    ▼                                                                     ▼
              [Gitleaks] [Semgrep] [SonarQube] [Trivy FS] [Checkov] [Dependency-Check]   │
                    └──────────────────────────────────┬──────────────────────────────────┘
                                                       ▼
                                                  [Security Gate]
                                                       │ (pass)
                                                       ▼
                                                  [Docker Build] → [Amazon ECR]
                                                       │
                                                       ▼
                                                  [Trivy Image Scan]
                                                       │ (pass)
                                                       ▼
                                                  [K8s Deploy Staging]
                                                       │
                                                       ▼
                                                  [OWASP ZAP DAST]
                                                       │ (pass)
                                                       ▼
                                                  [Security Gate Final]
                                                       │ (pass)
                                                       ▼
                                                  [Manual Approval] → [Production EKS]
```

## Key Security Requirements Derived

1. **No secrets in Git** → `.gitignore` + Gitleaks + Vault
2. **No insecure code** → Semgrep + SonarQube quality gate
3. **No vulnerable dependencies** → Trivy FS + Dependency-Check
4. **No insecure infrastructure** → Checkov on all `.tf` files
5. **No vulnerable container images** → Trivy image scan + non-root Dockerfile
6. **No runtime exploits** → OWASP ZAP DAST against staging
7. **No unauthorized cluster access** → K8s RBAC + NetworkPolicy + Admission Control
8. **Secrets at runtime only** → Vault + External Secrets Operator

## References

- OWASP DevSecOps Guideline: https://owasp.org/projects/devsecops-guideline
- OWASP Threat Dragon: https://owasp.org/www-project-threat-dragon/
- PyTM: Python Threat Modeling tool
