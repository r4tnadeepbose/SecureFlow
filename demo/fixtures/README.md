# Intentionally Vulnerable Fixtures

These files are **intentionally insecure** for demo/training purposes (SQLi/eval patterns, insecure Terraform). 

- `vulnerable_app.py` — vulnerable Python example (Semgrep findings)
- `terraform-insecure.tf` — insecure Terraform example (Checkov findings)

CI blocking scans target the clean paths (`application/`, `terraform/`). Use these fixtures for controlled demo evidence. Do not deploy them.