#!/usr/bin/env python3
"""
SecureFlow - Findings Comparator
Compares current build findings vs previous build to track new / resolved /
persistent findings (vulnerability tracking across builds).
"""

import argparse
import json
import os
import sys


def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def finding_key(f):
    return "|".join(str(f.get(k, "")) for k in
                    ("rule", "check_id", "alert", "vuln_id"))


def compare(current, previous):
    cur, prev = [], []
    for stage, data in current.get("stages", {}).items():
        for f in data.get("findings", []):
            cur.append({**f, "_stage": stage})
    for stage, data in previous.get("stages", {}).items():
        for f in data.get("findings", []):
            prev.append({**f, "_stage": stage})

    cur_keys = {finding_key(f) for f in cur}
    prev_keys = {finding_key(f) for f in prev}

    return {
        "new": [f for f in cur if finding_key(f) in (cur_keys - prev_keys)],
        "resolved": [f for f in prev if finding_key(f) in (prev_keys - cur_keys)],
        "persistent": [f for f in cur if finding_key(f) in (cur_keys & prev_keys)],
    }


def main():
    parser = argparse.ArgumentParser(description="Compare security findings across builds")
    parser.add_argument("--current", required=True)
    parser.add_argument("--previous", required=True)
    parser.add_argument("--output", default="reports/findings-comparison.json")
    args = parser.parse_args()

    current = load_json(args.current)
    previous = load_json(args.previous)

    if not current:
        print(f"[COMPARE] Current report not found: {args.current}", file=sys.stderr)
        sys.exit(1)

    if not previous:
        comparison = {"new": [], "resolved": [], "persistent": [],
                      "note": "Baseline build — no previous report."}
    else:
        comparison = compare(current, previous)

    c = comparison
    counts = {k: len(v) for k in ("new", "resolved", "persistent")}
    print(f"[COMPARE] New: {counts['new']} | Resolved: {counts['resolved']} | Persistent: {counts['persistent']}")

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(comparison, f, indent=2)
    print(f"[COMPARE] Written to {args.output}")

    # Fail if new CRITICAL/HIGH findings (usable as a gate)
    new_sev = [str(f.get("severity", f.get("risk", ""))).upper() for f in c.get("new", [])]
    critical_high = [s for s in new_sev if s in ("CRITICAL", "HIGH", "ERROR")]
    if critical_high:
        print(f"[COMPARE] WARNING: {len(critical_high)} new CRITICAL/HIGH findings!", file=sys.stderr)
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
