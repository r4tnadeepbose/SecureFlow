# Threat Model (Demo Scope)

## Assets
- Source code and CI configuration (pipeline integrity)
- Secrets/credentials (API keys, DB creds, tokens)
- Build artifacts and container images
- Staging application and its data

## Trust Boundaries
- Developer workstation -> GitHub (commits/PRs)
- GitHub -> CI runner (GitHub Actions / Jenkins)
- CI -> scanner tools and container registry
- Staging runtime -> internet/user input

## Main Threats (STRIDE-style)
| Threat | Example | Control in this repo |
|---|---|---|
| Spoofing | Unauthorized change to pipeline/policy | CODEOWNERS, PR review (repo setting), protected branches (recommended) |
| Tampering | Weaken security gate/policy in same PR | CODEOWNERS on `/security/` and gate script; review required |
| Repudiation | Unclear why build blocked/passed | JSON reports + gate report/summary artifacts |
| Information disclosure | Hardcoded secrets in code/logs | Gitleaks pre-commit + CI scan, `.env.example` placeholders |
| Denial of service | Vulnerable dependency / bad deploy config | Trivy SCA, Checkov, gated pipeline |
| Elevation of privilege | Insecure container/IaC/runtime patterns | Docker hardening, Checkov, K8s RBAC/NetworkPolicy configs (reference) |

## Limitations
- This is a demo scope, not a full production threat model.
- ZAP baseline is passive only; it does not prove absence of vulnerabilities.
- K8s/Vault/Terraform configs require real-environment validation.
