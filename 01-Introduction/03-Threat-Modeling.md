# Day 1: Threat Modeling (STRIDE)

## Application: SecureFlow 3-Tier Web App

- **Tier 1 (Frontend):** React (optional) — serves UI
- **Tier 2 (Backend):** Python FastAPI — business logic, database access
- **Tier 3 (Database):** PostgreSQL — persistent storage

## STRIDE Threat Model

### 1. Spoofing
**Threat:** An attacker obtains a hardcoded AWS access key from the source code and impersonates the application to AWS.
**Mitigation:**
- `scripts/scan-secrets.py` and `scripts/pre-commit-scan.sh` block hardcoded keys at commit time.
- Gitleaks scans repo history and CI for exposed keys.
- HashiCorp Vault provides short-lived dynamic credentials (no long-lived keys).
- K8s Vault agent injector injects secrets at runtime instead of `.env`.

### 2. Tampering
**Threat:** A developer (or compromised account) modifies Terraform to create a public S3 bucket or wildcard IAM policy.
**Mitigation:**
- `terraform/checkov.yaml` runs Checkov on all `.tf` files and blocks public S3 / wildcard IAM.
- `CODEOWNERS` requires security-team approval for `/terraform/` changes.
- Branch protection requires PR + status checks before merge to `main`.

### 3. Repudiation
**Threat:** A user denies performing an action (e.g., deleting data).
**Mitigation:**
- Audit log table in `application/database/init.sql`.
- K8s audit logging (enable in production).
- Git commit history with signed commits.

### 4. Information Disclosure
**Threat:** A `.env` file or `id_rsa` key is committed to Git, exposing database passwords and API tokens.
**Mitigation:**
- `.gitignore` blocks `.env`, `*.pem`, `id_rsa`, `*.tfstate`.
- K8s External Secrets Operator + Vault: Git contains only references, never secrets.
- Gitleaks detects any secrets that slip through.

### 5. Denial of Service
**Threat:** An attacker floods the FastAPI endpoint or exhausts cluster resources.
**Mitigation:**
- `k8s/resourcequota.yaml` limits pods, CPU, memory per namespace.
- Docker `--memory` and `--cpus` limits at runtime.
- Prometheus alerts on high request rates.

### 6. Elevation of Privilege
**Threat:** A compromised container escapes to the host or gains admin access.
**Mitigation:**
- Dockerfile runs as `USER appuser` (non-root).
- K8s `securityContext`: `runAsNonRoot`, `readOnlyRootFilesystem`, `capabilities: drop: ALL`.
- K8s RBAC: least-privilege `Role` + `RoleBinding` for the app ServiceAccount.
- K8s Admission Controller (`failurePolicy: Fail`) blocks non-compliant pods.

## Controls Mapping

| STRIDE | SecureFlow Control | File |
|--------|-------------------|------|
| Spoofing | Gitleaks + Vault dynamic creds | `.gitleaks.toml`, `vault/config.hcl` |
| Tampering | Checkov IaC scan | `03-IaC/terraform/checkov.yaml` |
| Repudiation | Audit log + Git history | `application/database/init.sql` |
| Information Disclosure | `.gitignore` + Vault + ESO | `.gitignore`, `05-Kubernetes/external-secret.yaml` |
| Denial of Service | ResourceQuota + runtime limits | `05-Kubernetes/resourcequota.yaml` |
| Elevation of Privilege | Non-root + RBAC + Admission Control | `k8s/deployment.yaml`, `k8s/role.yaml`, `k8s/admission-controller.yaml` |
