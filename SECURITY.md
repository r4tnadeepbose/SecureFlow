# Security Policy

## Reporting
- Do **not** open public issues for real vulnerabilities or leaked secrets.
- Use GitHub private vulnerability reporting (Security tab) if enabled, or contact the repository owner directly.
- Include reproduction steps, impact, affected files/versions, and a suggested fix if available.

## Scope
This repository is a demo/portfolio project. Reports are still welcome for:
- Secret exposure in code/history
- CI/gate bypasses
- Insecure defaults in demo configs
- Dependency/IaC vulnerabilities in maintained paths

## Response Targets (Best Effort)
- Acknowledge: within 7 days
- Triage/severity assessment: within 14 days
- Fix timeline: depends on severity and maintainer availability

## Secret Leak Handling
Follow `docs/incident-response.md` (contain, rotate/revoke, rewrite history, verify).

## Known limitations
- Commits are not GPG/SSH signed (no signing key is configured in this environment).
- The ZAP baseline is passive only (spider + passive rules); authenticated/active DAST is out of scope.
- Branch protection is applied via `scripts/setup-branch-protection.sh` (code), not by classic branch protection settings.
