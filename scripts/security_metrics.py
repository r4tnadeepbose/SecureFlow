#!/usr/bin/env python3
"""SecureFlow security metrics.

Emits a small, honest metrics summary from the artifacts the gate produces:

  - the last gate report (reports/security-gate-report.json), if present
  - the exceptions file (security/exceptions/exceptions.yml), for
    approved/expired/expiring-soon counts

Output is plain text (add --json for JSON). If no gate report exists yet,
it says so instead of inventing numbers.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATE_REPORT = ROOT / "reports" / "security-gate-report.json"
EXCEPTIONS = ROOT / "security" / "exceptions" / "exceptions.yml"


def load_yaml(path):
    try:
        import yaml
    except ImportError:
        print("PyYAML not installed; skipping exception metrics.", file=sys.stderr)
        return None
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description="SecureFlow security metrics")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    args = parser.parse_args()

    gate_data = None
    if GATE_REPORT.exists():
        try:
            gate_data = json.loads(GATE_REPORT.read_text(encoding="utf-8"))
        except Exception as exc:
            print("Gate report unreadable: %s" % exc, file=sys.stderr)
            gate_data = None

    exceptions_data = load_yaml(EXCEPTIONS) if EXCEPTIONS.exists() else None
    items = []
    if isinstance(exceptions_data, dict):
        items = exceptions_data.get("exceptions", []) or []

    today = datetime.now(timezone.utc).date()
    counts = {"template": 0, "approved": 0, "expired": 0, "other": 0}
    upcoming = []
    for ex in items:
        status = str(ex.get("status", "template")).strip().lower()
        counts[status] = counts.get(status, 0) + 1
        exp = ex.get("expires_at", "")
        if exp and status == "approved":
            try:
                exp_date = datetime.strptime(str(exp), "%Y-%m-%d").date()
                if exp_date >= today:
                    upcoming.append((ex.get("id", "?"), exp))
            except ValueError:
                pass

    lines = []
    lines.append("SecureFlow security metrics")
    if gate_data is None:
        lines.append("Gate report: none (run the gate to produce one)")
    else:
        lines.append("Gate report: %s" % GATE_REPORT)
        lines.append("Last evaluated: %s" % gate_data.get("evaluated_at", "?"))
        lines.append("Overall: %s" % ("PASSED" if gate_data.get("overall_passed") else "FAILED - BUILD BLOCKED"))
        lines.append("Total blocked findings: %s" % gate_data.get("total_blocked", 0))
        lines.append("Total reported (non-blocking) findings: %s" % gate_data.get("total_reported", 0))
        stages = gate_data.get("stages", {}) or {}
        for name, data in stages.items():
            lines.append("  [%s] %s: %s (blocked=%s, reported=%s)" % (
                name, data.get("tool", "?"), "PASS" if data.get("passed") else "BLOCK",
                data.get("blocked_count", 0), data.get("reported_count", 0)))
    lines.append("Exceptions: total=%d template=%d approved=%d expired=%d" % (
        len(items), counts.get("template", 0), counts.get("approved", 0), counts.get("expired", 0)))
    if upcoming:
        for ex_id, exp in sorted(upcoming, key=lambda x: x[1]):
            lines.append("  expiring soon: %s (expires %s)" % (ex_id, exp))

    if args.json:
        import json as _json
        print(_json.dumps({"gate_report": bool(gate_data), "total_exceptions": len(items),
                           "approved": counts.get("approved", 0), "expired": counts.get("expired", 0),
                           "upcoming": upcoming}, indent=2))
    else:
        print("\n".join(lines))


if __name__ == "__main__":
    main()
