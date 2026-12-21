# SecureFlow - Makefile ("m files")
# Common development and security operations for the AppSec portfolio pipeline.
.PHONY: help install pre-commit scan-secrets test build scan-sast scan-sca scan-iac scan-container scan-dast gate sonar clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-22s\033[0m %s\n", $$1, $$2}'

install: ## Install Python dev & security dependencies
	pip install -r 06-Application-Security/requirements.txt
	pip install semgrep checkov pre-commit pyyaml boto3 flask
	pre-commit install -c 02-Git/.pre-commit-config.yaml

pre-commit: ## Run pre-commit hooks on all files (blocks commits with secrets)
	pre-commit run --all-files -c 02-Git/.pre-commit-config.yaml

scan-secrets: ## Scan repo for hardcoded secrets (Python) — CI mode exits 1 on finds
	python scripts/scan-secrets.py --ci

scan-secrets-bash: ## Scan repo for hardcoded secrets (Bash)
	bash scripts/scan-secrets.sh .

test: ## Run application tests
	python -m pytest 06-Application-Security/ -v

build: ## Build Docker image (hardened, non-root)
	docker build -t secureflow-app:latest -f docker/Dockerfile .

scan-sast: ## SAST with Semgrep
	semgrep --config security/semgrep/rules.yml --error 06-Application-Security/

scan-sca: ## SCA dependency scan with Trivy
	trivy fs --severity CRITICAL,HIGH,MEDIUM .

scan-iac: ## IaC scan with Checkov (reads 03-IaC/terraform/checkov.yaml)
	checkov -d 03-IaC/terraform/ -c 03-IaC/terraform/checkov.yaml

scan-container: ## Container scan with Trivy
	trivy image --severity CRITICAL,HIGH secureflow-app:latest

scan-dast: ## DAST with OWASP ZAP (requires running app on :8000)
	docker run --network host --rm \
	  -v $$(pwd)/security/zap:/zap/config:ro \
	  -v $$(pwd)/reports/zap:/zap/wrk/:rw \
	  ghcr.io/zaproxy/zaproxy:stable \
	  zap-baseline.py -t http://localhost:8000 -J reports/zap-baseline.json

gate: ## Evaluate the security gate (blocks on policy violations)
	python scripts/security_gate.py --policy security/policies/security-policy.yml --reports reports --build $$BUILD

clean: ## Clean generated artifacts
	rm -rf reports/ .venv/ __pycache__/ .terraform/ *.tfstate* .scannerwork/
