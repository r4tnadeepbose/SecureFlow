# Incident Response Runbook (Secret Leak)

## Purpose
This runbook covers the response when a secret is committed to this repository (or suspected leaked). The SecureFlow demo already shows the key lesson: **removing a secret in a new commit is not enough** if it remains in git history.

## Triggers
- Gitleaks fails locally or in CI
- GitHub secret scanning / partner alert
- Manual report of exposed credential (token, key, password)

## Severity (Demo Guidance)
- **High/Critical:** valid cloud/API/DB credential, private key, production token
- **Medium:** expired/test credential with unknown exposure
- **Low:** fake placeholder flagged by scanner (confirm it is not real)

## Response Steps

### 1) Detect & Contain
- Identify the leaked value, file, commit, branch, and PR.
- Stop further exposure: block merge (CI gate), pause affected workflows if needed.
- Do **not** post the raw secret in issues/PR comments/chat logs.

### 2) Revoke / Rotate (first priority for real secrets)
- Revoke/disable the exposed credential at the provider immediately.
- Rotate replacement secret (new key/token/password).
- Update secret store (GitHub Actions secrets / vault / env manager) — never commit replacement.

### 3) Eradicate from Git History (if committed)
- Remove the secret from working tree and config.
- Rewrite history to remove the leaked value from commits (e.g., `git filter-repo` / BFG) on affected branches.
- Force-push rewritten branches only with approval (follow repo protection rules).
- Invalidate cached clones/forks as needed; communicate the rewrite.

### 4) Verify
- Re-run secret scan (Gitleaks) on full history and current tree.
- Confirm CI passes with clean reports.
- Confirm revoked credential no longer works.
- Confirm new credential is stored only in approved secret stores.

### 5) Document / Prevent Recurrence
- Record timeline, root cause, blast radius, and remediation.
- Add/adjust detection rule or allowlist only for confirmed false positives (with expiry/approval).
- Ensure pre-commit + CI secret scanning remain enabled.
- Add training/process fix (e.g., `.env.example` only, no real secrets in docs/screenshots).

## Evidence to Capture (for this project/demo)
- PR/check screenshot showing Gitleaks block
- Commit/PR showing remediation
- Scan result after cleanup
- Note confirming rotation/revocation (do not include secret value)

## Owners (Demo)
- **Developer/Reporter:** opens issue/PR and contains exposure
- **Maintainer/Security reviewer:** approves remediation and confirms rotation/cleanup
- **CI/Gate:** blocks merges when secret scan fails
