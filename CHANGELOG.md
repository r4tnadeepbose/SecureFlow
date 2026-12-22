# Changelog

## Unreleased
- Hardened security gate (fail-closed, manifest validation, exception expiry enforcement).
- Added CI action SHA pin enforcement.
- Added SBOM generation, image scan, and keyless signing artifacts (sign + verify).
- Added local kind deployment + ZAP baseline evidence.
- Added incident response runbook, ADRs, and security mapping docs.
- Removed unproven Jenkins/Java demo artifacts to reduce drift.
- Removed all dangling Jenkins/Maven/pom.xml/src-main-java references (.github/CODEOWNERS, 02-Git/CODEOWNERS, .gitleaks.toml, 07-DevSecOps-Pipeline/README.md). No top-level `src/` directory exists.
- Added hash-pinned gate dependencies: `requirements.txt` (PyYAML, pinned with hashes via pip-compile --generate-hashes; `requirements.in` is the source) and `requirements-dev.txt` (inherits from `requirements.txt`).
- CI now installs gate dependencies from `requirements.txt` (hash-pinned) instead of unpinned `pip install pyyaml`.
- Added Dependabot pip ecosystem for the root `requirements.txt`.
- Added `make demo`: one command reproducing blocked -> remediated -> passing (transcript: `docs/evidence/make-demo.txt`).
- Added `make metrics` (`scripts/security_metrics.py`) for gate report + exception expiry metrics.
- Hardened `k8s/demo/kind-demo.yaml` security context: `runAsNonRoot`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, dropped capabilities, seccomp RuntimeDefault, resource requests/limits.
- Added branch protection as code: `scripts/setup-branch-protection.sh` (mirrors `.github/branch-protection.md`).
- README updated: "Review this repo in 5 minutes" first; Quick Start now make-first; governance notes (branch protection as code, k8s security context, pinned requirements, commit signing limitation).
- Evidence index rewritten with claim -> artifact -> commit SHA; proof pack added under `docs/evidence/proof/` (unit test output, failing action-pin check, real manifest JSON, expired-exception gate run, cosign verify output, clean-vs-demo guardrail test body).
- Proof pack regenerated at final main commit for provenance.
