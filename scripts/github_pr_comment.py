#!/usr/bin/env python3
"""
SecureFlow - GitHub PR Commenter
Posts security findings as a comment on the PR that triggered the build.
Developer feedback without leaving GitHub.

Required env: GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_EVENT_PATH
"""

import argparse
import json
import os
import sys


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_pr_number(event_path):
    with open(event_path, "r", encoding="utf-8") as f:
        event = json.load(f)
    pr = event.get("pull_request", {})
    if pr.get("number"):
        return pr["number"]
    issue = event.get("issue", {})
    if issue.get("number"):
        return issue["number"]
    return None


def build_comment(report):
    lines = []
    lines.append("## 🛡️ SecureFlow Security Scan Results")
    lines.append("")
    lines.append(f"Build: #{report.get('build_number', '?')}")
    lines.append(f"Overall: {'✅ PASSED all security gates' if report.get('overall_passed') else '❌ FAILED — build blocked'}")
    lines.append(f"Blocked: {report.get('total_blocked', 0)} | Reported: {report.get('total_reported', 0)}")
    lines.append("")

    if report.get("overall_passed"):
        lines.append("All security checks passed. 🎉")
        lines.append("")
        lines.append("---")
        lines.append("SecureFlow automated DevSecOps pipeline")
        return "\n".join(lines)

    lines.append("### Findings by stage")
    lines.append("")
    lines.append("| Stage | Tool | Status | Blocked | Reported |")
    lines.append("|-------|------|--------|---------|----------|")
    for stage, data in report.get("stages", {}).items():
        status = "✅ Pass" if data.get("passed") else "❌ Block"
        lines.append(f"| {stage} | {data.get('tool','')} | {status} | "
                     f"{data.get('blocked_count',0)} | {data.get('reported_count',0)} |")
    lines.append("")

    lines.append("### Top findings")
    lines.append("")
    lines.append("| Stage | Check / Rule | File / Resource | Severity |")
    lines.append("|-------|--------------|-----------------|----------|")
    count = 0
    for stage, data in report.get("stages", {}).items():
        for f in data.get("findings", []):
            if count >= 15:
                break
            sev = str(f.get("severity", f.get("risk", "unknown"))).upper()
            rule = f.get("rule", f.get("check_id", f.get("alert", "")))
            loc = f.get("file", f.get("resource", f.get("url", "")))
            lines.append(f"| {stage} | {rule} | {loc} | {sev} |")
            count += 1
    lines.append("")

    lines.append("### Remediation")
    lines.append("- **GitLeaks:** remove hardcoded secrets; use Vault or environment variables.")
    lines.append("- **Semgrep:** use parameterised queries; escape HTML output; avoid `pickle`.")
    lines.append("- **Trivy:** upgrade vulnerable packages to patched versions.")
    lines.append("- **Checkov:** enable S3 block-public-access, encryption, restrict security groups.")
    lines.append("- **Trivy image:** use minimal base image; rebuild with patched OS packages.")
    lines.append("- **OWASP ZAP:** fix XSS/SQLi; add missing security headers.")
    lines.append("")
    lines.append("See the full report in the CI/CD build artifacts.")
    lines.append("")
    lines.append("---")
    lines.append("SecureFlow automated DevSecOps pipeline")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Post security findings to a GitHub PR")
    parser.add_argument("--report", required=True)
    parser.add_argument("--event", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    token = os.getenv("GITHUB_TOKEN")
    repo = os.getenv("GITHUB_REPOSITORY")
    if not token or not repo and not args.dry_run:
        print("[PR COMMENT] GITHUB_TOKEN / GITHUB_REPOSITORY not set.", file=sys.stderr)
        sys.exit(2)

    report = load_json(args.report)
    pr_number = get_pr_number(args.event)
    if not pr_number:
        print("[PR COMMENT] Could not determine PR number from event.", file=sys.stderr)
        sys.exit(1)

    body = build_comment(report)

    if args.dry_run:
        print("=== DRY RUN: PR comment ===")
        print(body)
        print(f"\n(Would post to PR #{pr_number} in {repo})")
        sys.exit(0)

    import urllib.request, urllib.error
    url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
    data = json.dumps({"body": body}).encode("utf-8")
    req = urllib.request.Request(
        url, data=data,
        headers={
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "secureflow-pr-commenter",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as resp:
            if resp.status in (200, 201):
                print(f"[PR COMMENT] Posted to PR #{pr_number}")
            else:
                print(f"[PR COMMENT] Unexpected status {resp.status}", file=sys.stderr)
                sys.exit(1)
    except urllib.error.HTTPError as e:
        print(f"[PR COMMENT] HTTP {e.code}: {e.read().decode()}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
