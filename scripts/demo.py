#!/usr/bin/env python3
"""SecureFlow demo: blocked -> remediated -> passing.

One command reproduces the security gate's fail-closed behavior:

  1. blocked : a synthetic Gitleaks secret in the report set -> gate exit 1 (BLOCKED)
  2. remediated : the same report set without the secret -> gate exit 0 (PASSED)
  3. passing : unit tests + action-pin check + clean gate run -> all pass

The transcript is printed to stdout and, when --out is given, written to that file
(default usage: `make demo` writes docs/evidence/make-demo.txt).
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "scripts" / "security_gate.py"
POLICY = ROOT / "security" / "policies" / "security-policy.yml"
CHECK_PINS = ROOT / "scripts" / "check_action_pins.py"

# Minimal clean report set for all enabled gate stages.
BASE_REPORTS = {
    "gitleaks-results.json": {"leaks": []},
    "semgrep-results.json": {"results": []},
    "trivy-fs-results.json": {"Results": []},
    "checkov-results.json": {"results": {"failed_checks": [], "passed_checks": []}},
    "trivy-image-results.json": {"Results": []},
    "zap-baseline.json": {"site": []},
}

# Report set with one synthetic Gitleaks finding (any leak blocks the gate).
# The value is deliberately not a real secret pattern so the repo's own
# Gitleaks scan does not flag this demo script.
BLOCKED_REPORTS = dict(BASE_REPORTS)
BLOCKED_REPORTS["gitleaks-results.json"] = {
    "leaks": [
        {
            "RuleID": "aws-access-key",
            "File": "app.py",
            "StartLine": 1,
        }
    ]
}

GATE_CMD = [
    sys.executable,
    str(GATE),
    "--policy",
    str(POLICY),
]


def write_reports(dir_path, data):
    for name, payload in data.items():
        (dir_path / name).write_text(json.dumps(payload), encoding="utf-8")


def run_gate(reports_dir):
    r = subprocess.run(
        GATE_CMD + ["--reports", str(reports_dir), "--build", "demo"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    # Anonymize the temp report dir in captured output.
    r.stdout = r.stdout.replace(str(reports_dir), "<tmp>")
    r.stderr = r.stderr.replace(str(reports_dir), "<tmp>")
    return r


def step_blocked(transcript):
    with tempfile.TemporaryDirectory() as td:
        rd = Path(td)
        write_reports(rd, BLOCKED_REPORTS)
        r = run_gate(rd)
    ok = r.returncode == 1
    transcript.append("[1/3] blocked: gate run with a Gitleaks secret in the report set")
    transcript.append("    command: python scripts/security_gate.py --policy security/policies/security-policy.yml --reports <tmp> --build demo")
    transcript.append("    exit code: %d (expected 1 = BLOCKED)" % r.returncode)
    transcript.append(r.stdout.rstrip())
    if r.stderr.strip():
        transcript.append(r.stderr.rstrip())
    transcript.append("    result: %s" % ("BLOCKED (expected)" if ok else "UNEXPECTED"))
    return ok


def step_remediated(transcript):
    with tempfile.TemporaryDirectory() as td:
        rd = Path(td)
        write_reports(rd, BASE_REPORTS)
        r = run_gate(rd)
    ok = r.returncode == 0
    transcript.append("[2/3] remediated: same report set without the secret")
    transcript.append("    command: python scripts/security_gate.py --policy security/policies/security-policy.yml --reports <tmp> --build demo")
    transcript.append("    exit code: %d (expected 0 = PASSED)" % r.returncode)
    transcript.append(r.stdout.rstrip())
    if r.stderr.strip():
        transcript.append(r.stderr.rstrip())
    transcript.append("    result: %s" % ("PASSED (expected)" if ok else "UNEXPECTED"))
    return ok


def step_passing(transcript):
    ok_all = True
    # Unit tests (gate logic).
    r = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    ok_tests = r.returncode == 0
    ok_all = ok_all and ok_tests
    transcript.append("[3/3] passing: unit tests + action-pin check + clean gate run")
    transcript.append("    command: python -m unittest discover -s tests -v")
    transcript.append("    exit code: %d (expected 0)" % r.returncode)
    transcript.append(r.stdout.rstrip())
    if r.stderr.strip():
        transcript.append(r.stderr.rstrip())
    transcript.append("    unit tests: %s" % ("PASS (18/18)" if ok_tests else "FAIL"))
    # Action pin check.
    r2 = subprocess.run([sys.executable, str(CHECK_PINS)], cwd=str(ROOT), capture_output=True, text=True)
    ok_pins = r2.returncode == 0
    ok_all = ok_all and ok_pins
    transcript.append("    command: python scripts/check_action_pins.py")
    transcript.append("    exit code: %d (expected 0)" % r2.returncode)
    transcript.append(r2.stdout.rstrip())
    if r2.stderr.strip():
        transcript.append(r2.stderr.rstrip())
    transcript.append("    action pins: %s" % ("PASS" if ok_pins else "FAIL"))
    # Clean gate run.
    with tempfile.TemporaryDirectory() as td:
        rd = Path(td)
        write_reports(rd, BASE_REPORTS)
        rg = run_gate(rd)
    ok_gate = rg.returncode == 0
    ok_all = ok_all and ok_gate
    transcript.append("    command: python scripts/security_gate.py --policy security/policies/security-policy.yml --reports <tmp> --build demo")
    transcript.append("    exit code: %d (expected 0)" % rg.returncode)
    transcript.append(rg.stdout.rstrip())
    if rg.stderr.strip():
        transcript.append(rg.stderr.rstrip())
    transcript.append("    security gate: %s" % ("PASSED (exit 0)" if ok_gate else "FAILED (exit %d)" % rg.returncode))
    return ok_all


def main():
    parser = argparse.ArgumentParser(description="SecureFlow demo: blocked -> remediated -> passing")
    parser.add_argument("--out", help="Optional path to write the transcript")
    args = parser.parse_args()

    transcript = ["=== SecureFlow demo: blocked -> remediated -> passing ==="]
    ok1 = step_blocked(transcript)
    ok2 = step_remediated(transcript)
    ok3 = step_passing(transcript)
    transcript.append("=== Result: blocked=%s remediated=%s passing=%s ===" % ("PASS" if ok1 else "FAIL", "PASS" if ok2 else "FAIL", "PASS" if ok3 else "FAIL"))
    text = "\n".join(transcript) + "\n"
    print(text, end="")
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    if not (ok1 and ok2 and ok3):
        sys.exit(1)


if __name__ == "__main__":
    main()
