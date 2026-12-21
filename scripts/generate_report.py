#!/usr/bin/env python3
"""
SecureFlow - Security Report Generator
Aggregates all scanner results + gate decision into JSON + HTML reports.
"""

import argparse
import json
import os
from datetime import datetime, timezone


def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def count_by_severity(findings):
    counts = {}
    for f in findings:
        sev = str(f.get("severity", f.get("risk", "UNKNOWN"))).upper()
        counts[sev] = counts.get(sev, 0) + 1
    return counts


def build_report(reports_dir, build_number):
    gate_report = load_json(os.path.join(reports_dir, "security-gate-report.json"))
    if not gate_report:
        print("[REPORT] No security-gate-report.json found. Run security_gate.py first.", file=sys.stderr)
        sys.exit(1)

    stages = gate_report.get("stages", {})
    total_blocked = gate_report.get("total_blocked", 0)
    total_reported = gate_report.get("total_reported", 0)

    report = {
        "build_number": build_number,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "overall_passed": gate_report.get("overall_passed", False),
        "total_blocked": total_blocked,
        "total_reported": total_reported,
        "stages": {},
    }

    for stage_name, data in stages.items():
        findings = data.get("findings", [])
        report["stages"][stage_name] = {
            "tool": data.get("tool", ""),
            "passed": data.get("passed", False),
            "blocked_count": data.get("blocked_count", 0),
            "reported_count": data.get("reported_count", 0),
            "severity_counts": count_by_severity(findings),
            "findings": findings,
        }

    os.makedirs(reports_dir, exist_ok=True)
    json_path = os.path.join(reports_dir, "security-report.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    html_path = os.path.join(reports_dir, "security-report.html")
    write_html_report(report, html_path)

    print(f"[REPORT] JSON: {json_path}")
    print(f"[REPORT] HTML: {html_path}")
    print(f"[REPORT] Overall: {'PASSED' if report['overall_passed'] else 'FAILED'} "
          f"(blocked={total_blocked}, reported={total_reported})")


SEV_COLORS = {
    "CRITICAL": "#c0392b", "HIGH": "#e67e22", "MEDIUM": "#f1c40f",
    "LOW": "#2ecc71", "UNKNOWN": "#95a5a6", "ERROR": "#c0392b", "WARNING": "#e67e22",
}


def write_html_report(report, path):
    rows = ""
    for stage, data in report["stages"].items():
        status_class = "pass" if data["passed"] else "fail"
        status_text = "PASS" if data["passed"] else "BLOCK"
        counts = data.get("severity_counts", {})
        counts_html = "".join(
            f'<span class="sev sev-{k.lower()}">{k}: {v}</span>'
            for k, v in counts.items()
        )
        rows += f"""
        <tr>
            <td>{stage}</td>
            <td>{data.get('tool','')}</td>
            <td class="{status_class}">{status_text}</td>
            <td>{data.get('blocked_count',0)}</td>
            <td>{data.get('reported_count',0)}</td>
            <td>{counts_html}</td>
        </tr>
        """

    finding_rows = ""
    for stage, data in report["stages"].items():
        for f in data.get("findings", [])[:20]:
            sev = str(f.get("severity", f.get("risk", "unknown"))).upper()
            color = SEV_COLORS.get(sev, "#95a5a6")
            finding_rows += f"""
            <tr>
                <td>{stage}</td>
                <td>{f.get('rule', f.get('check_id', f.get('alert','')))}</td>
                <td>{f.get('file', f.get('resource', f.get('url','')))}</td>
                <td>{f.get('vuln_id', f.get('title', f.get('message','')))}</td>
                <td style="color:{color}">{sev}</td>
            </tr>
            """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>SecureFlow Security Report - Build {report['build_number']}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
          background: #0f172a; color: #e2e8f0; margin: 0; padding: 24px; }}
  .container {{ max-width: 1100px; margin: 0 auto; }}
  h1 {{ margin: 0 0 8px 0; font-size: 24px; }}
  .subtitle {{ color: #94a3b8; margin-bottom: 24px; }}
  .badge {{ display: inline-block; padding: 4px 10px; border-radius: 12px;
            font-size: 12px; font-weight: 700; text-transform: uppercase; }}
  .badge.pass {{ background: #16a34a; color: #fff; }}
  .badge.fail {{ background: #dc2626; color: #fff; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 16px;
           background: #1e293b; }}
  th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid #334155; }}
  th {{ background: #334155; color: #94a3b8; font-size: 12px; text-transform: uppercase; }}
  tr:hover {{ background: #253147; }}
  .sev {{ display: inline-block; padding: 2px 8px; border-radius: 6px;
          font-size: 11px; font-weight: 700; color: #fff; }}
  .sev.critical {{ background: #c0392b; }}
  .sev.high {{ background: #e67e22; }}
  .sev.medium {{ background: #f1c40f; color: #000; }}
  .sev.low {{ background: #2ecc71; }}
  .sev.unknown {{ background: #95a5a6; }}
  .summary {{ display: flex; gap: 16px; margin-bottom: 24px; }}
  .card {{ background: #1e293b; padding: 16px 20px; border-radius: 8px;
           flex: 1; border: 1px solid #334155; }}
  .card .big {{ font-size: 28px; font-weight: 800; }}
  .card .label {{ color: #94a3b8; font-size: 13px; }}
  .finding-table {{ margin-top: 24px; }}
</style>
</head>
<body>
<div class="container">
  <h1>SecureFlow Security Report</h1>
  <div class="subtitle">
    Build #{report['build_number']} &nbsp;|&nbsp;
    Generated: {report['generated_at']} &nbsp;|&nbsp;
    <span class="badge {'pass' if report['overall_passed'] else 'fail'}">
      {'PASSED' if report['overall_passed'] else 'FAILED — BUILD BLOCKED'}
    </span>
  </div>

  <div class="summary">
    <div class="card">
      <div class="big">{report['total_blocked']}</div>
      <div class="label">Blocked Findings</div>
    </div>
    <div class="card">
      <div class="big">{report['total_reported']}</div>
      <div class="label">Reported Findings</div>
    </div>
    <div class="card">
      <div class="big">{len(report['stages'])}</div>
      <div class="label">Scanner Stages</div>
    </div>
  </div>

  <table>
    <thead>
      <tr>
        <th>Stage</th><th>Tool</th><th>Status</th><th>Blocked</th><th>Reported</th><th>Severity Breakdown</th>
      </tr>
    </thead>
    <tbody>{rows}</tbody>
  </table>

  <table class="finding-table">
    <thead>
      <tr><th>Stage</th><th>Rule / Check</th><th>File / Resource</th><th>Detail</th><th>Severity</th></tr>
    </thead>
    <tbody>{finding_rows}</tbody>
  </table>

  <p style="margin-top:32px;color:#64748b;font-size:12px;">
    SecureFlow — Automated DevSecOps Security Pipeline. Generated automatically by CI/CD.
  </p>
</div>
</body>
</html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


def main():
    parser = argparse.ArgumentParser(description="SecureFlow Security Report Generator")
    parser.add_argument("--reports", required=True)
    parser.add_argument("--build", default="local")
    args = parser.parse_args()
    build_report(args.reports, args.build)


if __name__ == "__main__":
    main()
