# Evidence Index

Real evidence artifacts for SecureFlow claims. Raw scanner outputs stay in `reports/` (gitignored).

| Claim | Evidence | Commit / Notes |
|---|---|---|
| PR blocked by secret scan | `pr-blocked-gitleaks-secret.png` | PR #2 / blocked by Gitleaks (real GitHub PR) |
| Branch protection/ruleset configured | `branch-protection-ruleset-1.png`, `branch-protection-ruleset-2.png` | GitHub ruleset screenshots (main) |
| Clean CI run passed | `pr-clean-ci-passed.png` | PR #6 / clean CI green |
| Local gate blocks vulnerable fixture | `local-gate-blocked.txt`, `local-gate-blocked-summary.json` | Local run (sanitized summary) |
| Local gate passes clean reports | `local-gate-pass.txt`, `local-gate-pass-summary.json` | Local clean run |
| ZAP baseline (local staging) | `zap-baseline-summary.json`, `zap-baseline-report.html` | Passive baseline, 0 FAIL / 3 WARN / 65 PASS |
| K8s deploy proof (local kind) | `k8s-kind-pods.txt`, `k8s-kind-svc.txt`, `k8s-kind-deploy.txt`, `zap-baseline-k8s-summary.json`, `zap-baseline-k8s.html` | Local kind deploy + ZAP baseline |

## Notes
- Do not commit raw reports containing secrets.
- Evidence is tied to PRs/commits in git history; see `git log --oneline` for full provenance.
