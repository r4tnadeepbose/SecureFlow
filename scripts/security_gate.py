#!/usr/bin/env python3
"""
SecureFlow - Security Gate Engine
=================================

Reads results from all security scanners, applies the policy defined in
security/policies/security-policy.yml, and decides whether the build is
allowed to proceed to deployment.

Exit codes:
  0 - All security gates passed
  1 - Security gate failed (build blocked)
  2 - Configuration / tool error
"""

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


def load_yaml(path):
    if yaml is None:
        print("[SECURITY GATE] PyYAML not installed. Install with: pip install -r requirements.txt", file=sys.stderr)
        sys.exit(2)
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_json(path):
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception as exc:  # noqa: BLE001
        return {"__parse_error__": str(exc)}


def now_iso():
    return datetime.now(timezone.utc).isoformat()


class GateResult:
    def __init__(self, stage, tool, passed, findings, blocked_count, reported_count):
        self.stage = stage
        self.tool = tool
        self.passed = passed
        self.findings = findings
        self.blocked_count = blocked_count
        self.reported_count = reported_count


def missing_report_result(stage, tool, path):
    # Fail closed: an enabled control with no evidence is not a pass.
    return GateResult(
        stage,
        tool,
        False,
        [{
            "rule": "missing-report",
            "message": f"Expected report not found: {path}. Scanner may not have run; failing closed.",
            "severity": "CRITICAL",
        }],
        1,
        0,
    )


# ---------------------------------------------------------------------------
# Evaluators
# ---------------------------------------------------------------------------
def evaluate_gitleaks(results, policy_cfg):
    blocked = 0
    reported = 0
    findings = []
    leaks = []
    if isinstance(results, dict):
        leaks = results.get("leaks", []) or results.get("results", []) or []
    elif isinstance(results, list):
        leaks = results
    for leak in leaks:
        if not isinstance(leak, dict):
            continue
        findings.append({
            "rule": leak.get("RuleID") or leak.get("rule_id", "unknown"),
            "secret": leak.get("Secret") or leak.get("secret", ""),
            "file": leak.get("File") or leak.get("file", ""),
            "line": leak.get("StartLine") or leak.get("start_line", 0),
            "severity": "critical",
        })
        blocked += 1  # any secret = block
    return GateResult("gitleaks", "gitleaks", blocked == 0, findings, blocked, reported)


def evaluate_semgrep(results, policy_cfg):
    blocked = 0
    reported = 0
    findings = []
    for res in (results.get("results", []) if isinstance(results, dict) else []):
        sev = (res.get("extra", {}).get("severity", "WARNING") or "WARNING").upper()
        findings.append({
            "rule": res.get("check_id", "unknown"),
            "message": res.get("extra", {}).get("message", ""),
            "file": res.get("path", ""),
            "line": (res.get("start", {}) or {}).get("line", 0),
            "severity": sev,
        })
        if sev == "ERROR":
            blocked += 1
        else:
            reported += 1
    return GateResult("sast", "semgrep", blocked == 0, findings, blocked, reported)


def evaluate_trivy_dependency(results, policy_cfg):
    blocked = 0
    reported = 0
    findings = []
    block_on = (policy_cfg.get("block_on_severity", "high") or "high").lower()
    severities_to_block = {"CRITICAL", "HIGH"}
    if block_on == "medium":
        severities_to_block.add("MEDIUM")
    for target in (results.get("Results", []) or []) if isinstance(results, dict) else []:
        for vuln in (target.get("Vulnerabilities", []) or []):
            sev = (vuln.get("Severity", "UNKNOWN") or "UNKNOWN").upper()
            findings.append({
                "target": target.get("Target", ""),
                "vuln_id": vuln.get("VulnerabilityID", ""),
                "pkg": vuln.get("PkgName", ""),
                "installed_version": vuln.get("InstalledVersion", ""),
                "fixed_version": vuln.get("FixedVersion", ""),
                "severity": sev,
                "title": vuln.get("Title", ""),
            })
            if sev in severities_to_block:
                blocked += 1
            else:
                reported += 1
    return GateResult("dependency", "trivy", blocked == 0, findings, blocked, reported)


def evaluate_checkov(results, policy_cfg):
    blocked = 0
    reported = 0
    findings = []
    results_obj = results.get("results", []) if isinstance(results, dict) else []
    if isinstance(results_obj, dict):
        failed = results_obj.get("failed_checks", []) or []
        # Only failed checks are findings to evaluate; passed checks are evidence.
        checks = failed
    elif isinstance(results_obj, list):
        checks = results_obj
    else:
        checks = []
    soft_fail_checks = set(policy_cfg.get("soft_fail_checks", []))
    always_block = set(policy_cfg.get("always_block_checks", []))
    block_on = (policy_cfg.get("block_on_severity", "medium") or "medium").lower()
    severities_to_block = {"CRITICAL", "HIGH"}
    if block_on == "medium":
        severities_to_block.add("MEDIUM")
    for check in checks:
        if not isinstance(check, dict):
            continue
        check_id = check.get("check_id", "unknown")
        severity = (check.get("severity") or "MEDIUM").upper()
        findings.append({
            "check_id": check_id,
            "check_name": check.get("check_name", ""),
            "resource": check.get("resource", ""),
            "file": check.get("file_path", ""),
            "line": check.get("file_line_range", check.get("file_line", 0)),
            "severity": severity,
        })
        if check_id in always_block:
            blocked += 1
        elif check_id in soft_fail_checks:
            reported += 1
        elif severity in severities_to_block:
            blocked += 1
        else:
            reported += 1
    return GateResult("iac", "checkov", blocked == 0, findings, blocked, reported)


def evaluate_trivy_image(results, policy_cfg):
    blocked = 0
    reported = 0
    findings = []
    block_on = (policy_cfg.get("block_on_severity", "high") or "high").lower()
    severities_to_block = {"CRITICAL", "HIGH"}
    if block_on == "medium":
        severities_to_block.add("MEDIUM")
    for target in (results.get("Results", []) or []) if isinstance(results, dict) else []:
        for vuln in (target.get("Vulnerabilities", []) or []):
            sev = (vuln.get("Severity", "UNKNOWN") or "UNKNOWN").upper()
            findings.append({
                "target": target.get("Target", ""),
                "class": target.get("Class", ""),
                "vuln_id": vuln.get("VulnerabilityID", ""),
                "pkg": vuln.get("PkgName", ""),
                "severity": sev,
                "title": vuln.get("Title", ""),
            })
            if sev in severities_to_block:
                blocked += 1
            else:
                reported += 1
    return GateResult("container", "trivy", blocked == 0, findings, blocked, reported)


def evaluate_zap(results, policy_cfg):
    blocked = 0
    reported = 0
    findings = []
    alerts = []
    if isinstance(results, dict):
        alerts = results.get("alerts", []) or []
        if isinstance(alerts, dict):
            alerts = alerts.get("alerts", [])
        # ZAP baseline JSON sometimes nests under site[]
        if not alerts and isinstance(results.get("site"), list):
            for site in results.get("site", []):
                alerts.extend(site.get("alerts", []) or [])
    elif isinstance(results, list):
        alerts = results
    block_on = (policy_cfg.get("block_on_severity", "medium") or "medium").lower()
    severities_to_block = {"high"}
    if block_on == "medium":
        severities_to_block.add("medium")
    for alert in alerts:
        if not isinstance(alert, dict):
            continue
        risk = (alert.get("risk") or alert.get("riskdesc", "informational")).lower()
        # riskdesc can be like "High (Medium)" - take first token
        risk = risk.split(" ", 1)[0]
        findings.append({
            "alert": alert.get("alert", alert.get("name", "")),
            "risk": risk,
            "confidence": alert.get("confidence", ""),
            "url": alert.get("url", ""),
            "description": (alert.get("description", "") or "")[:300],
            "severity": risk.upper(),
        })
        if risk in severities_to_block:
            blocked += 1
        else:
            reported += 1
    return GateResult("dast", "zap", blocked == 0, findings, blocked, reported)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def run_gate(policy_path, reports_dir, build_number):
    policy = load_yaml(policy_path) or {}

    stage_to_policy = {
        "gitleaks": "gitleaks",
        "sast": "semgrep",
        "dependency": "trivy_dependency",
        "iac": "checkov",
        "container": "trivy_image",
        "dast": "owasp_zap",
    }
    stage_order = ["gitleaks", "sast", "dependency", "iac", "container", "dast"]

    results_files = {
        "gitleaks": os.path.join(reports_dir, "gitleaks-results.json"),
        "sast": os.path.join(reports_dir, "semgrep-results.json"),
        "dependency": os.path.join(reports_dir, "trivy-fs-results.json"),
        "iac": os.path.join(reports_dir, "checkov-results.json"),
        "container": os.path.join(reports_dir, "trivy-image-results.json"),
        "dast": os.path.join(reports_dir, "zap-baseline.json"),
    }

    evaluators = {
        "gitleaks": evaluate_gitleaks,
        "sast": evaluate_semgrep,
        "dependency": evaluate_trivy_dependency,
        "iac": evaluate_checkov,
        "container": evaluate_trivy_image,
        "dast": evaluate_zap,
    }

    stage_results = {}
    overall_passed = True
    total_blocked = 0
    total_reported = 0

    for stage_key in stage_order:
        policy_section = stage_to_policy[stage_key]
        stage_cfg = policy.get(policy_section, {})
        if not stage_cfg.get("enabled", True):
            continue

        res_file = results_files[stage_key]
        results = load_json(res_file)

        if results is None:
            gate_result = missing_report_result(stage_key, stage_cfg.get("tool", stage_key), res_file)
        elif isinstance(results, dict) and "__parse_error__" in results:
            gate_result = GateResult(
                stage_key,
                stage_cfg.get("tool", stage_key),
                False,
                [{"rule": "invalid-report", "message": f"Report could not be parsed: {results['__parse_error__']}", "severity": "CRITICAL"}],
                1,
                0,
            )
        else:
            try:
                gate_result = evaluators[stage_key](results, stage_cfg)
            except Exception as exc:  # noqa: BLE001
                gate_result = GateResult(
                    stage_key,
                    stage_cfg.get("tool", stage_key),
                    False,
                    [{"rule": "evaluator-error", "message": str(exc), "severity": "CRITICAL"}],
                    1,
                    0,
                )

        stage_results[stage_key] = {
            "tool": gate_result.tool,
            "passed": gate_result.passed,
            "blocked_count": gate_result.blocked_count,
            "reported_count": gate_result.reported_count,
            "findings": gate_result.findings,
        }

        if not gate_result.passed:
            overall_passed = False
        total_blocked += gate_result.blocked_count
        total_reported += gate_result.reported_count

        status = "PASS" if gate_result.passed else "BLOCK"
        print(
            f"[SECURITY GATE] {stage_key:15s} ({gate_result.tool:12s}) -> {status}  "
            f"blocked={gate_result.blocked_count} reported={gate_result.reported_count}"
        )

    policy_hash = hashlib.sha256(Path(policy_path).read_bytes()).hexdigest() if Path(policy_path).exists() else None
    gate_report = {
        "build_number": build_number,
        "evaluated_at": now_iso(),
        "policy": policy_path,
        "policy_sha256": policy_hash,
        "overall_passed": overall_passed,
        "total_blocked": total_blocked,
        "total_reported": total_reported,
        "stages": stage_results,
    }

    os.makedirs(reports_dir, exist_ok=True)
    out_path = os.path.join(reports_dir, "security-gate-report.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(gate_report, f, indent=2)

    summary_path = os.path.join(reports_dir, "security-gate-summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write("SecureFlow Security Gate Report\n")
        f.write("===============================\n")
        f.write(f"Build: {build_number}\n")
        f.write(f"Evaluated: {now_iso()}\n")
        f.write(f"Overall: {'PASSED' if overall_passed else 'FAILED - BUILD BLOCKED'}\n\n")
        for stage, data in stage_results.items():
            f.write(
                f"[{stage}] {data['tool']}: {'PASS' if data['passed'] else 'BLOCK'} "
                f"(blocked={data['blocked_count']}, reported={data['reported_count']})\n"
            )

    print(f"\n[SECURITY GATE] Report: {out_path}")
    print(f"[SECURITY GATE] Overall: {'PASSED' if overall_passed else 'FAILED - BUILD BLOCKED'}")
    print(f"[SECURITY GATE] Blocked={total_blocked} Reported={total_reported}")
    return 0 if overall_passed else 1


def validate_manifest(manifest_path, policy_path, build_number, require_manifest):
    if not manifest_path:
        if require_manifest:
            return False, "Manifest required but not provided"
        return True, None
    manifest = load_json(manifest_path)
    if manifest is None:
        return (False, f"Manifest not found: {manifest_path}") if require_manifest else (True, None)
    if isinstance(manifest, dict) and "__parse_error__" in manifest:
        return False, f"Manifest invalid JSON: {manifest['__parse_error__']}"
    expected_hash = hashlib.sha256(Path(policy_path).read_bytes()).hexdigest()
    manifest_hash = manifest.get("policy_sha256")
    if manifest_hash and manifest_hash != expected_hash:
        return False, f"Policy hash mismatch (manifest={manifest_hash}, actual={expected_hash})"
    manifest_build = str(manifest.get("build_number", "")) if manifest.get("build_number") is not None else ""
    if manifest_build and str(build_number) and manifest_build != str(build_number):
        return False, f"Build number mismatch (manifest={manifest_build}, actual={build_number})"
    return True, None


def validate_exceptions(exceptions_path, require_file=False):
    if not exceptions_path:
        return True, None
    if not os.path.exists(exceptions_path):
        if require_file:
            return False, f"Exceptions file not found: {exceptions_path}"
        return True, None
    try:
        data = load_yaml(exceptions_path)
    except Exception as exc:  # noqa: BLE001
        return False, f"Exceptions file invalid: {exc}"
    items = (data or {}).get("exceptions", []) if isinstance(data, dict) else []
    if not isinstance(items, list):
        return False, "Exceptions file invalid: 'exceptions' must be a list"
    today = datetime.now(timezone.utc).date()
    for i, ex in enumerate(items):
        if not isinstance(ex, dict):
            return False, f"Exception[{i}] must be a mapping"
        status = str(ex.get("status", "approved")).strip().lower()
        if status in ("template", "revoked", "expired", "draft"):
            continue
        required = ["id", "tool", "justification", "approver", "requested_by", "expires_at"]
        missing = [k for k in required if not str(ex.get(k, "")).strip()]
        if missing:
            return False, f"Exception {ex.get('id', i)} missing fields: {', '.join(missing)}"
        try:
            expires = datetime.strptime(str(ex["expires_at"]).strip(), "%Y-%m-%d").date()
        except Exception:
            return False, f"Exception {ex.get('id', i)} has invalid expires_at (expected YYYY-MM-DD)"
        if expires < today:
            return False, f"Exception {ex.get('id', i)} is expired ({ex['expires_at']})"
    return True, None


def main():
    parser = argparse.ArgumentParser(description="SecureFlow Security Gate Engine")
    parser.add_argument("--policy", required=True)
    parser.add_argument("--reports", required=True)
    parser.add_argument("--build", default="local")
    parser.add_argument("--manifest", help="Optional manifest.json to validate (binds report to policy/build)")
    parser.add_argument("--require-manifest", action="store_true", help="Fail if manifest is missing/invalid")
    parser.add_argument("--exceptions", default=os.path.join("security", "exceptions", "exceptions.yml"), help="Path to exceptions YAML (validated for expiry/required fields)")
    parser.add_argument("--require-exceptions-file", action="store_true", help="Fail if exceptions file is missing")
    args = parser.parse_args()
    if not os.path.exists(args.policy):
        print(f"[SECURITY GATE] Policy not found: {args.policy}", file=sys.stderr)
        sys.exit(2)
    ok, err = validate_manifest(args.manifest, args.policy, args.build, args.require_manifest)
    if not ok:
        print(f"[SECURITY GATE] Manifest validation failed: {err}", file=sys.stderr)
        sys.exit(2)
    ok, err = validate_exceptions(args.exceptions, args.require_exceptions_file)
    if not ok:
        print(f"[SECURITY GATE] Exceptions validation failed: {err}", file=sys.stderr)
        sys.exit(2)
    sys.exit(run_gate(args.policy, args.reports, args.build))


if __name__ == "__main__":
    main()
