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
1. **Developer pushes code** to GitHub.
2. **GitHub Actions** triggers the pipeline automatically.
3. **Gitleaks** scans for exposed secrets — blocks the build if any are found.
4. **Semgrep** runs SAST on the source code — fails on critical security issues.
5. **Trivy** scans dependencies for known CVEs — fails on HIGH+ severity.
6. **Checkov** scans Terraform infrastructure for misconfigurations — fails on policy violations.
7. **Security Gate** evaluates all results against the security policy — blocks deployment if any stage fails.
8. **Approved builds** proceed to staging and production deployment.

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
