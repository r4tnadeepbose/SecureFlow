# SecureFlow - Security Policy

## Supported Versions
| Version | Supported |
|---------|-----------|
| 1.x     | ✅        |

## Reporting a Vulnerability

Please do NOT open public issues for security vulnerabilities.
Contact the security team at `security@secureflow.example` or use GitHub
Security Advisories (private).

## Disclosure Policy

- We will acknowledge receipt within 48 hours.
- We will provide an initial assessment within 5 business days.
- We will coordinate a timeline for remediation and public disclosure.

## Security Controls in this Repository

- Secrets are scanned with GitLeaks (pre-commit + CI).
- SAST is performed with Semgrep + SonarQube on every push/PR.
- SCA is performed with Trivy + Dependency-Check.
- IaC is scanned with Checkov (checkov.yaml) on all Terraform files.
- Container images are scanned with Trivy.
- DAST is performed with OWASP ZAP against staging.
- A security gate enforces policy and blocks vulnerable deployments.
- Kubernetes workloads are hardened with RBAC, NetworkPolicy, non-root
  containers, read-only rootfs, dropped capabilities, and resource quotas.
- Secrets are managed via HashiCorp Vault (Vault agent injector / ESO in K8s).

## Safe Handling

- Never commit `.env`, `id_rsa`, `*.pem`, `*.tfstate`, or real credentials.
- Use `.env` templates only; keep real values in Vault/CI secrets.
- All `.tfstate` and `.terraform/` directories are gitignored.
