# Evidence Index

Real evidence artifacts for SecureFlow claims. Raw scanner outputs stay in eports/ (gitignored).

| Claim | Evidence | Notes |
|---|---|---|
| PR blocked by secret scan | pr-blocked-gitleaks-secret.png | Gitleaks failed; downstream checks skipped; merge blocked |
| Branch protection/ruleset configured | ranch-protection-ruleset-1.png, ranch-protection-ruleset-2.png | Screenshots from GitHub settings |
| Clean CI run passed | pr-clean-ci-passed.png | All checks green on PR |
| Local gate blocks vulnerable fixture | local-gate-blocked.txt, local-gate-blocked-summary.json | Sanitized summary |
| Local gate passes clean reports | local-gate-pass.txt, local-gate-pass-summary.json | Clean fixture run |
| ZAP baseline (local staging) | zap-baseline-summary.json, zap-baseline-report.html | Passive baseline, 0 FAIL / 3 WARN / 65 PASS |
| K8s deploy proof (local kind) | k8s-kind-pods.txt, k8s-kind-svc.txt, k8s-kind-deploy.txt, zap-baseline-k8s-summary.json, zap-baseline-k8s.html | App deployed to kind; ZAP run against port-forwarded service |

## Notes
- Do not commit raw reports containing secrets.
- Prefer adding commit SHA/build ID in future evidence filenames/captions.
