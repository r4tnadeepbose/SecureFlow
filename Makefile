# SecureFlow - Makefile
# Unified local entrypoints (Linux/macOS; Windows can use scripts/run-scans.ps1).

.PHONY: help test scan-secrets scan-sast scan-sca scan-iac gate scan-all demo clean

help:
	@echo "Targets: test, scan-secrets, scan-sast, scan-sca, scan-iac, gate, scan-all, clean"

test:
	python -m unittest discover -s tests -v

scan-secrets:
	mkdir -p reports
	gitleaks detect --source . --config .gitleaks.toml --report-path reports/gitleaks-results.json --report-format json

scan-sast:
	mkdir -p reports
	semgrep --config security/semgrep/rules.yml --json --output reports/semgrep-results.json application/ 06-Application-Security/

scan-sca:
	mkdir -p reports
	trivy fs --skip-dirs .git,reports,node_modules,target --format json --output reports/trivy-fs-results.json .

scan-iac:
	mkdir -p reports
	checkov -d terraform/ --framework terraform -o json > reports/checkov-results.json

gate:
	python scripts/security_gate.py --policy security/policies/security-policy.yml --reports reports --build local

scan-all: scan-secrets scan-sast scan-sca scan-iac gate

demo:
	python -m unittest discover -s tests -v
	python scripts/check_action_pins.py
	@echo "Run local scans with: make scan-all (tools required) or .\\scripts\\run-scans.ps1 all on Windows"

clean:
	rm -rf reports .pytest_cache __pycache__ target
