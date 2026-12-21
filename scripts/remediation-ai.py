#!/usr/bin/env python3
"""
SecureFlow - AI-assisted remediation helper
===========================================

A lightweight "AI" remediation assistant: it reads a security scan report
and suggests remediation steps for each finding. In a real product-security
setup this would call an LLM; here we use rule-based suggestions so it runs
offline with no API key required.

Usage:
    python scripts/remediation-ai.py --report reports/security-report.json
    python scripts/remediation-ai.py --report reports/security-report.json --format md
"""

import argparse
import json
import sys
from pathlib import Path


REMEDIATION = {
    # Gitleaks / secrets
    "aws-access-key": "Remove the AWS key from source. Store it in HashiCorp Vault or AWS Secrets Manager and inject via environment variables at runtime. Rotate the exposed key immediately.",
    "aws-secret-key": "Remove the AWS secret key from source. Use IAM roles for EC2/EKS or Vault agent injection. Rotate the exposed key immediately.",
    "generic-api-key": "Move the API key/token/password to a secrets manager (Vault, AWS Secrets Manager, GitHub Secrets). Never commit it to Git.",
    "stripe-secret-key": "Remove the Stripe key from source. Use Stripe's recommended environment-variable injection and rotate the key.",
    "github-token": "Remove the GitHub token from source. Use a GitHub App installation token or fine-grained personal access token stored in GitHub Secrets.",
    "private key block": "Never commit private keys. Store private keys in Vault or a KMS and mount them into pods as volumes.",
    "id_rsa": "Remove SSH private keys from the repository. Use ssh-agent forwarding or Vault SSH secrets.",
    "dotenv reference": "Keep .env files out of Git (.gitignore). Use .env.example for documentation and inject real values via CI/CD secrets or Vault.",

    # Semgrep / SAST
    "secureflow.sql-injection-string-concat": "Use parameterised queries (SQLAlchemy / psycopg2 %s placeholders) instead of string concatenation. Never interpolate user input into SQL.",
    "secureflow.sql-injection-f-string": "Use parameterised queries instead of f-strings / .format() in SQL.",
    "secureflow.reflected-xss": "Escape user input before rendering in HTML. Use a template engine (Jinja2) with auto-escaping enabled.",
    "secureflow.hardcoded-secret": "Move the hardcoded secret to Vault or environment variables.",
    "secureflow.insecure-deserialization-pickle": "Replace pickle.loads() with JSON or another safe serialisation format for untrusted data.",
    "secureflow.run-as-root-dockerfile": "Add a non-root user (USER appuser) to the Dockerfile and run the container as that user.",

    # Trivy / SCA
    "CVE": "Upgrade the affected package to the fixed version listed in the scan report. Run `pip install --upgrade <package>` and re-scan.",
    "fastapi": "Upgrade FastAPI to a patched version (>=0.100.0).",
    "openssl": "Upgrade the base image / openssl package to a patched version and rebuild the container image.",

    # Checkov / IaC
    "CKV_AWS_20": "Enable 'Block public access' on the S3 bucket. Do not set acl = public-read.",
    "CKV_AWS_21": "Enable server-side encryption (SSE-S3 or SSE-KMS) on the S3 bucket.",
    "CKV_AWS_29": "Restrict security group ingress. Do not allow 0.0.0.0/0 on all ports.",
    "CKV_AWS_37": "Remove hardcoded secrets from Terraform. Use variable interpolation with sensitive = true and Vault/Secrets Manager.",
    "CKV_AWS_45": "Enable RDS storage encryption and disable public access on the database instance.",

    # ZAP / DAST
    "Cross Site Scripting (Reflected)": "Sanitise and escape all user-supplied input. Implement Content-Security-Policy headers.",
    "Cross Site Scripting (Persistent)": "Sanitise input on storage and escape on output. Use CSP.",
    "SQL Injection": "Use parameterised queries. Validate and type-check all input.",
    "Missing Security Header": "Add X-Content-Type-Options, X-Frame-Options, Strict-Transport-Security, and Content-Security-Policy headers.",
    "Insecure Cookie": "Set Secure, HttpOnly, and SameSite attributes on all session cookies.",
}


def remediate(finding):
    rule = finding.get("rule", finding.get("check_id", finding.get("alert", ""))).lower()
    vuln = finding.get("vuln_id", "").upper()
    title = finding.get("title", finding.get("message", finding.get("description", ""))).lower()

    # Direct rule match
    for key, advice in REMEDIATION.items():
        if key.lower() in rule or key.lower() in title:
            return advice

    # CVE match
    if vuln.startswith("CVE"):
        return REMEDIATION["CVE"]

    # Severity-based generic
    sev = finding.get("severity", finding.get("risk", "")).lower()
    if sev in ("critical", "high"):
        return "Review and fix immediately. This is a high-severity finding that blocks deployment."
    if sev in ("medium", "warning"):
        return "Review and fix before the next release."
    return "Review the finding and apply the vendor-recommended remediation."


def build_comment(report):
    lines = []
    lines.append("## 🤖 SecureFlow AI Remediation Suggestions")
    lines.append("")
    lines.append("Automated remediation guidance for each security finding. Apply these before re-pushing.")
    lines.append("")

    for stage, data in report.get("stages", {}).items():
        findings = data.get("findings", [])
        if not findings:
            continue
        lines.append(f"### {stage} ({data.get('tool', '')})")
        lines.append("")
        for f in findings[:10]:  # cap for readability
            rule = f.get("rule", f.get("check_id", f.get("alert", "unknown")))
            loc = f.get("file", f.get("resource", f.get("url", "")))
            sev = f.get("severity", f.get("risk", "unknown")).upper()
            advice = remediate(f)
            lines.append(f"- **{rule}** (`{loc}`) — severity: `{sev}`")
            lines.append(f"  - Fix: {advice}")
        lines.append("")

    lines.append("> Generated by SecureFlow AI remediation assistant (offline, rule-based).")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="AI-assisted remediation suggestions")
    parser.add_argument("--report", required=True, help="Path to security-report.json")
    parser.add_argument("--format", choices=["md", "txt"], default="md", help="Output format")
    args = parser.parse_args()

    report_path = Path(args.report)
    if not report_path.exists():
        print(f"[remediation-ai] Report not found: {report_path}", file=sys.stderr)
        sys.exit(2)

    report = json.loads(report_path.read_text(encoding="utf-8"))
    output = build_comment(report)
    print(output)


if __name__ == "__main__":
    main()
