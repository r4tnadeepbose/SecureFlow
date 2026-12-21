# Evidence

Real local evidence artifacts (sanitized). Raw scanner reports may contain sensitive strings and are gitignored under `reports/`.

## Included (real)
- `pr-blocked-gitleaks-secret.png` — GitHub PR blocked by required checks: Gitleaks failed, downstream scans skipped, merge blocked (review required).
- `local-gate-blocked.txt` — real local run summary (blocked)
- `local-gate-blocked-summary.json` — sanitized gate summary from blocked run
- `local-gate-pass-summary.json` — real gate pass on clean fixture reports
- `local-gate-pass.txt` — console output from clean pass run

## Still to capture (best credibility boost)
- GitHub Actions PR run link/screenshot: failing (intentional vuln) then passing after fix
- Jenkins stage view / console screenshot (local Jenkins)
- ZAP baseline report from a running staging app
- Branch protection / required checks screenshot (GitHub settings)

## Notes
- Do not commit raw reports containing secrets.
- Include commit SHA/build ID in filenames or captions when adding screenshots.
