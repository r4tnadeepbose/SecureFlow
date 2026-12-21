# Day 1: DevSecOps Mindset & Threat Modeling

## What is DevSecOps?

DevSecOps = **Development + Security + Operations**.

It means baking security into every phase of the SDLC instead of bolting it on at the end.

## Shift Left vs. Shield Right

| Concept | Meaning |
|---------|---------|
| **Shift Left** | Find and fix security issues as early as possible (commit, build, PR). Cheaper to fix. |
| **Shield Right** | Protect the running application in production (monitoring, runtime protection, incident response). |

**SecureFlow does both:** shift-left scanning (Gitleaks, Semgrep, SonarQube, Checkov) + shield-right monitoring (Prometheus, Grafana, K8s NetworkPolicy, Admission Control).

## The 2026 Landscape

- **AI-driven attacks**: Automated vulnerability discovery, AI-generated phishing, polymorphic malware.
- **AI-driven defense**: AI-assisted remediation suggestions, automated PR comments, intelligent triage.

SecureFlow includes `scripts/remediation-ai.py` for AI-assisted fix suggestions.

## Threat Modeling (STRIDE)

Before writing code, we perform a threat model for the 3-tier application using the **STRIDE** framework:

| STRIDE | Threat | Example in SecureFlow | Mitigation |
|--------|--------|----------------------|------------|
| **S**poofing | Impersonating a user/service | Attacker uses stolen AWS key | Gitleaks blocks keys; Vault issues short-lived creds |
| **T**ampering | Modifying code/infra | Attacker changes Terraform to open S3 | Checkov scans TF; CODEOWNERS + branch protection |
| **R**epudiation | Denying an action | Developer claims they didn't commit a secret | Git commit signing + audit logs |
| **I**nformation Disclosure | Exposing sensitive data | `.env` committed to Git | `.gitignore`; Vault; K8s External Secrets Operator |
| **D**enial of Service | Overwhelming the app | Flooding the FastAPI endpoint | K8s ResourceQuota; rate limiting |
| **E**levation of Privilege | Gaining admin access | Container runs as root | Non-root Dockerfile; K8s RBAC least privilege |

## Hands-on Lab

Perform a threat model for the 3-tier web application (React → FastAPI → PostgreSQL) using OWASP Threat Dragon or PyTM, then map each threat to a control in this repository.
