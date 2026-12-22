# Evidence Index

Real evidence artifacts for SecureFlow claims. Raw scanner outputs stay in `reports/` (gitignored).

| Claim | Evidence | Commit / PR |
|---|---|---|
| PR blocked by secret scan | `pr-blocked-gitleaks-secret.png` | PR #2 / commit `2f46950284a7ddab9ce3654c3c6737457d634cee` |
| Branch protection ruleset configured | `branch-protection-ruleset-1.png`, `branch-protection-ruleset-2.png` | commit `fc86edada9e61041cee073678ea8ef0c9f28e406` |
| Clean CI run passed | `pr-clean-ci-passed.png` | PR #6 / commit `34e25910e59a311ea45f562cb666847c366e05b0` |
| Local gate blocks vulnerable fixture | `local-gate-blocked.txt`, `local-gate-blocked-summary.json` | commit `5cf040f6289ef5c9d068d57166b494add24ac5ee` |
| Local gate passes clean reports | `local-gate-pass.txt`, `local-gate-pass-summary.json` | commit `5cf040f6289ef5c9d068d57166b494add24ac5ee` |
| ZAP baseline (local staging) | `zap-baseline-summary.json`, `zap-baseline-report.html` | commit `c4f913e04e564567b1a5bb1da15714b7061e5d0d` |
| K8s deploy proof (local kind) | `k8s-kind-pods.txt`, `k8s-kind-svc.txt`, `k8s-kind-deploy.txt`, `zap-baseline-k8s-summary.json`, `zap-baseline-k8s.html` | commit `5175d3afb17690920896a9e579e3b00b147b26e9` (captured at that commit; not re-run at final HEAD because kind is not installed in this environment) |
| `make demo` (blocked → remediated → passing) | `make-demo.txt` | PR #25 (proof pack regenerated at final main commits) |
| Proof pack: unit tests | `proof/unit-test-output.txt` | PR #25 (proof pack regenerated at final main commits) |
| Proof pack: action-pin check failure | `proof/check-action-pin-failure.txt` | PR #25 (proof pack regenerated at final main commits) |
| Proof pack: manifest | `proof/manifest.json` | PR #25 (proof pack regenerated at final main commits) |
| Proof pack: manifest validation (gate + `--require-manifest`) | `proof/manifest-validation.txt` | PR #25 (proof pack regenerated at final main commits) |
| Proof pack: expired exception gate run | `proof/expired-exception-gate.txt` | PR #25 (proof pack regenerated at final main commits) |
| Proof pack: cosign verify | `proof/cosign-verify.txt` | PR #25 (proof pack regenerated at final main commits) |
| Proof pack: clean-vs-demo guardrail test | `proof/guardrail-test.txt` | PR #25 (proof pack regenerated at final main commits) |

## Notes
- Do not commit raw reports containing secrets.
- Evidence is tied to PRs/commits in git history; see `git log --oneline` for full provenance.
- The proof pack under `proof/` contains actual command output (test run, failing pin check, manifest JSON, expired-exception gate run, cosign verify output, and the clean-vs-demo guardrail test body) so claims can be verified, not just summarized.
