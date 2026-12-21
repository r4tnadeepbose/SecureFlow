# OWASP DevSecOps Mapping (Demo)

| OWASP DevSecOps area | Control in SecureFlow | Evidence |
|---|---|---|
| Pre-commit / Secrets | Gitleaks config + pre-commit hook | `.gitleaks.toml`, `.pre-commit-config.yaml`, blocked PR screenshot |
| SAST | Semgrep rules on clean app path | `security/semgrep/rules.yml`, CI workflow |
| SCA / Dependency vuln | Trivy FS scan | `ci-security.yml`, gate report artifacts |
| IaC Security | Checkov + Terraform validate | `terraform/`, CI logs/artifacts |
| DAST (baseline) | OWASP ZAP baseline against running app | `docs/evidence/zap-baseline-*.html/json` |
| Policy/Gating | Fail-closed gate with manifest/exception validation | `scripts/security_gate.py`, `tests/test_security_gate.py` |
| Supply Chain | SHA-pinned actions, SBOM, keyless signing | `scripts/check_action_pins.py`, CI SBOM/sign job |

*Note:* This is a demo mapping, not a formal compliance attestation.
