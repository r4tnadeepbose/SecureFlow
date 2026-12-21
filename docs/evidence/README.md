# Evidence

Store real execution evidence here (do not fake screenshots).

## Minimum evidence to capture
- `gate-tests.png` / terminal output: `python -m unittest discover -s tests -v`
- `gitleaks-blocked.png`: CI run failing due to secret finding
- `semgrep-blocked.png`: Semgrep finding blocking gate
- `trivy-blocked.png`: vulnerable dependency/image finding
- `checkov-blocked.png`: IaC misconfiguration finding
- `zap-baseline-report.html/json`: baseline scan output from staging
- `security-gate-report.json`: blocked and passing examples

## Notes
- Include commit SHA/build ID in filenames or captions.
- Do not commit real secrets or sensitive internal logs.
