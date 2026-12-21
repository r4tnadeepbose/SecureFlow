import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "security_gate.py"
POLICY = ROOT / "security" / "policies" / "security-policy.yml"


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def base_reports(dir_path: Path):
    # Minimal clean reports for all enabled stages
    write_json(dir_path / "gitleaks-results.json", {"leaks": []})
    write_json(dir_path / "semgrep-results.json", {"results": []})
    write_json(dir_path / "trivy-fs-results.json", {"Results": []})
    write_json(dir_path / "checkov-results.json", {"results": {"failed_checks": [], "passed_checks": []}})
    write_json(dir_path / "trivy-image-results.json", {"Results": []})
    write_json(dir_path / "zap-baseline.json", {"site": []})


def run_gate(reports_dir: Path, policy: Path = POLICY):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--policy", str(policy), "--reports", str(reports_dir), "--build", "test"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )


class SecurityGateTests(unittest.TestCase):
    def test_passes_when_all_reports_clean(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            r = run_gate(rd)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            report = json.loads((rd / "security-gate-report.json").read_text(encoding="utf-8"))
            self.assertTrue(report["overall_passed"])
            self.assertEqual(report["total_blocked"], 0)

    def test_fails_closed_when_report_missing(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            (rd / "semgrep-results.json").unlink()  # missing
            r = run_gate(rd)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            report = json.loads((rd / "security-gate-report.json").read_text(encoding="utf-8"))
            self.assertFalse(report["overall_passed"])
            self.assertFalse(report["stages"]["sast"]["passed"])
            self.assertEqual(report["stages"]["sast"]["findings"][0]["rule"], "missing-report")

    def test_blocks_on_gitleaks_secret(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            write_json(rd / "gitleaks-results.json", {"leaks": [{"RuleID": "aws-key", "File": "app.py", "StartLine": 1}]})
            r = run_gate(rd)
            self.assertEqual(r.returncode, 1)
            report = json.loads((rd / "security-gate-report.json").read_text(encoding="utf-8"))
            self.assertFalse(report["stages"]["gitleaks"]["passed"])
            self.assertGreaterEqual(report["stages"]["gitleaks"]["blocked_count"], 1)

    def test_blocks_on_semgrep_error(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            write_json(rd / "semgrep-results.json", {"results": [{"check_id": "sql", "path": "a.py", "start": {"line": 1}, "extra": {"severity": "ERROR", "message": "bad"}}]})
            r = run_gate(rd)
            self.assertEqual(r.returncode, 1)
            report = json.loads((rd / "security-gate-report.json").read_text(encoding="utf-8"))
            self.assertFalse(report["stages"]["sast"]["passed"])

    def test_blocks_on_high_trivy_vuln(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            write_json(rd / "trivy-fs-results.json", {"Results": [{"Target": "req.txt", "Vulnerabilities": [{"VulnerabilityID": "CVE-1", "PkgName": "x", "InstalledVersion": "1", "Severity": "HIGH", "Title": "t"}]}]})
            r = run_gate(rd)
            self.assertEqual(r.returncode, 1)
            report = json.loads((rd / "security-gate-report.json").read_text(encoding="utf-8"))
            self.assertFalse(report["stages"]["dependency"]["passed"])

    def test_blocks_on_checkov_failed_check(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            write_json(rd / "checkov-results.json", {"results": {"failed_checks": [{"check_id": "CKV_AWS_20", "check_name": "S3 public", "severity": "HIGH", "file_path": "main.tf", "resource": "aws_s3_bucket.x"}], "passed_checks": []}})
            r = run_gate(rd)
            self.assertEqual(r.returncode, 1)
            report = json.loads((rd / "security-gate-report.json").read_text(encoding="utf-8"))
            self.assertFalse(report["stages"]["iac"]["passed"])

    def test_blocks_on_zap_high_alert(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            write_json(rd / "zap-baseline.json", {"site": [{"alerts": [{"alert": "XSS", "riskcode": "3", "riskdesc": "High (Medium)", "confidence": "Medium", "desc": "x"}]}]})
            r = run_gate(rd)
            self.assertEqual(r.returncode, 1)
            report = json.loads((rd / "security-gate-report.json").read_text(encoding="utf-8"))
            self.assertFalse(report["stages"]["dast"]["passed"])

    def test_missing_policy_returns_config_error(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            r = run_gate(rd, policy=Path(td) / "nope.yml")
            self.assertEqual(r.returncode, 2)

    def test_malformed_json_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            (rd / "trivy-fs-results.json").write_text("{not json", encoding="utf-8")
            r = run_gate(rd)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            report = json.loads((rd / "security-gate-report.json").read_text(encoding="utf-8"))
            self.assertFalse(report["stages"]["dependency"]["passed"])

    def test_manifest_policy_hash_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            manifest = rd / "manifest.json"
            manifest.write_text(json.dumps({"policy_sha256": "wrong", "build_number": "test"}), encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), "--policy", str(POLICY), "--reports", str(rd), "--build", "test", "--manifest", str(manifest), "--require-manifest"], cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("Policy hash mismatch", r.stdout + r.stderr)

    def test_manifest_build_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            policy_hash = __import__('hashlib').sha256(POLICY.read_bytes()).hexdigest()
            manifest = rd / "manifest.json"
            manifest.write_text(json.dumps({"policy_sha256": policy_hash, "build_number": "other"}), encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), "--policy", str(POLICY), "--reports", str(rd), "--build", "test", "--manifest", str(manifest), "--require-manifest"], cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("Build number mismatch", r.stdout + r.stderr)

    def test_manifest_valid_allows_gate(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            policy_hash = __import__('hashlib').sha256(POLICY.read_bytes()).hexdigest()
            manifest = rd / "manifest.json"
            manifest.write_text(json.dumps({"policy_sha256": policy_hash, "build_number": "test"}), encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), "--policy", str(POLICY), "--reports", str(rd), "--build", "test", "--manifest", str(manifest), "--require-manifest"], cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_expired_approved_exception_fails(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            ex = rd / "exceptions.yml"
            ex.write_text('''exceptions:
  - id: EX-1
    tool: semgrep
    justification: test
    approver: sec
    requested_by: dev
    expires_at: "2000-01-01"
    status: approved
''', encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), "--policy", str(POLICY), "--reports", str(rd), "--build", "test", "--exceptions", str(ex)], cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("expired", (r.stdout + r.stderr).lower())

    def test_template_exception_does_not_fail(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            ex = rd / "exceptions.yml"
            ex.write_text('''exceptions:
  - id: EX-1
    tool: semgrep
    justification: example
    approver: sec
    requested_by: dev
    expires_at: "2000-01-01"
    status: template
''', encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), "--policy", str(POLICY), "--reports", str(rd), "--build", "test", "--exceptions", str(ex)], cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_manifest_missing_when_required_fails(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            r = subprocess.run([sys.executable, str(SCRIPT), "--policy", str(POLICY), "--reports", str(rd), "--build", "test", "--manifest", str(rd / 'missing.json'), "--require-manifest"], cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("Manifest", r.stdout + r.stderr)

    def test_approved_exception_missing_approver_fails(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            ex = rd / "exceptions.yml"
            ex.write_text('''exceptions:
  - id: EX-2
    tool: semgrep
    justification: test
    approver: ""
    requested_by: dev
    expires_at: "2099-01-01"
    status: approved
''', encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), "--policy", str(POLICY), "--reports", str(rd), "--build", "test", "--exceptions", str(ex)], cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("missing fields", (r.stdout + r.stderr).lower())

    def test_approved_exception_missing_expiry_fails(self):
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            base_reports(rd)
            ex = rd / "exceptions.yml"
            ex.write_text('''exceptions:
  - id: EX-3
    tool: semgrep
    justification: test
    approver: sec
    requested_by: dev
    status: approved
''', encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), "--policy", str(POLICY), "--reports", str(rd), "--build", "test", "--exceptions", str(ex)], cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("missing fields", (r.stdout + r.stderr).lower())

    def test_demo_insecure_fixture_is_outside_clean_scan_path(self):
        # Guardrail: vulnerable demo fixture exists but clean IaC path is separate.
        self.assertTrue((ROOT / 'demo/fixtures/terraform-insecure.tf').exists())
        self.assertTrue((ROOT / 'terraform/main.tf').exists())
        insecure = (ROOT / 'demo/fixtures/terraform-insecure.tf').read_text(encoding='utf-8')
        clean = (ROOT / 'terraform/main.tf').read_text(encoding='utf-8')
        self.assertIn('0.0.0.0/0', insecure)
        self.assertNotIn('0.0.0.0/0', clean)


if __name__ == "__main__":
    unittest.main()
