#!/usr/bin/env python3
"""
SecureFlow - Secret / credential scanner (bash or Python alternative)
=====================================================================

Scans a repository (or a list of files) for hardcoded passwords, secret
tokens, API keys, private keys, and .env references.

Usage:
    python scripts/scan-secrets.py                    # scan whole repo
    python scripts/scan-secrets.py --path application # scan one folder
    python scripts/scan-secrets.py --file main.py     # scan one file
    python scripts/scan-secrets.py --ci               # CI mode (exit 1 on finds)

Exit codes:
    0 - no secrets found
    1 - secrets found (use --ci to fail builds)
"""

import argparse
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Patterns: passwords, secret tokens, API keys, private keys, env files
# ---------------------------------------------------------------------------
PATTERNS = [
    ("AWS Access Key ID", r"AKIA[0-9A-Z]{16}"),
    ("AWS Secret Key label", r"(?i)aws[_-]?secret[_-]?access[_-]?key"),
    ("Stripe secret key", r"sk_(live|test)_[0-9a-zA-Z]{24,}"),
    ("GitHub token", r"gh[pousr]_[0-9a-zA-Z]{36,}"),
    ("Generic password/secret/token assignment",
     r"(?i)(password|passwd|pwd|secret|api[_-]?key|token|access[_-]?key)\s*[:=]\s*['\"]?\S{6,}['\"]?"),
    ("Private key block", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("SSH private key file", r"id_rsa"),
    ("Dotenv reference", r"\.env\b"),
]

# Files / folders to ignore during a repo scan
IGNORE_DIRS = {".git", ".github", "node_modules", ".venv", "venv", "__pycache__", "reports", ".terraform"}
IGNORE_FILES = {".gitignore", ".pre-commit-config.yaml", "secrets.baseline"}


def scan_text(content, source_name):
    """Return list of (line_no, label, matched_text) for every finding."""
    findings = []
    for idx, line in enumerate(content.splitlines(), start=1):
        for label, pattern in PATTERNS:
            for m in re.finditer(pattern, line):
                findings.append((idx, label, m.group(0)[:80]))
    return findings


def scan_file(path: Path):
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:  # binary / unreadable
        return []
    return scan_text(content, str(path))


def scan_repo(root: Path):
    all_findings = {}  # path -> [(line, label, match)]
    for f in root.rglob("*"):
        if not f.is_file():
            continue
        if any(part in IGNORE_DIRS for part in f.parts):
            continue
        if f.name in IGNORE_FILES:
            continue
        # skip very large files
        if f.stat().st_size > 2_000_000:
            continue
        findings = scan_file(f)
        if findings:
            all_findings[str(f)] = findings
    return all_findings


def print_findings(findings_map):
    total = 0
    for path, findings in findings_map.items():
        print(f"\n{path}")
        for line_no, label, match in findings:
            print(f"  line {line_no:4d}  [{label}]  {match}")
            total += 1
    return total


def main():
    parser = argparse.ArgumentParser(description="Scan for hardcoded secrets and tokens")
    parser.add_argument("--path", default=".", help="Folder to scan (default: current dir)")
    parser.add_argument("--file", help="Single file to scan")
    parser.add_argument("--ci", action="store_true", help="Exit 1 if any secret is found (CI mode)")
    parser.add_argument("--report", help="Write gitleaks-compatible JSON report to this path")
    args = parser.parse_args()

    root = Path(args.path)

    if args.file:
        target = Path(args.file)
        if not target.exists():
            print(f"[scan-secrets] File not found: {target}", file=sys.stderr)
            sys.exit(2)
        findings_map = {str(target): scan_file(target)}
    else:
        findings_map = scan_repo(root)

    total = print_findings(findings_map)

    if args.report:
        leaks = []
        for path, findings in findings_map.items():
            for line_no, label, match in findings:
                leaks.append({"RuleID": label, "File": path, "StartLine": line_no, "Secret": match})
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps({"leaks": leaks}, indent=2), encoding="utf-8")
        print(f"Report written: {report_path}")

    print("\n------------------------------------------------------------")
    print(f"SecureFlow secret scan complete: {total} finding(s)")
    if total:
        print("Remove hardcoded secrets. Use .env (gitignored), Vault, or a secrets manager.")
        if args.ci:
            sys.exit(1)
    else:
        print("No hardcoded secrets detected.")

    sys.exit(0 if total == 0 or not args.ci else 1)


if __name__ == "__main__":
    main()
