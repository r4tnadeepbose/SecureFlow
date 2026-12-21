#!/usr/bin/env python3
"""Fail if any GitHub Action in workflow files is not pinned to a full commit SHA."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_DIRS = [
    ROOT / ".github" / "workflows",
    ROOT / "07-DevSecOps-Pipeline" / ".github" / "workflows",
]
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)")


def main() -> int:
    bad = []
    checked = 0
    for d in WORKFLOW_DIRS:
        if not d.exists():
            continue
        for wf in sorted(d.glob("*.yml")) + sorted(d.glob("*.yaml")):
            for i, line in enumerate(wf.read_text(encoding="utf-8").splitlines(), 1):
                m = USES_RE.match(line)
                if not m:
                    continue
                ref = m.group(1).strip()
                if ref.startswith("./") or ref.startswith("docker://"):
                    continue
                checked += 1
                if "@" not in ref:
                    bad.append(f"{wf.relative_to(ROOT)}:{i}: missing @ref -> {ref}")
                    continue
                _, version = ref.rsplit("@", 1)
                if not SHA_RE.fullmatch(version):
                    bad.append(f"{wf.relative_to(ROOT)}:{i}: not a full SHA -> {ref}")
    if bad:
        print("[action-pin-check] FAIL")
        for b in bad:
            print(" -", b)
        return 1
    print(f"[action-pin-check] PASS ({checked} action refs checked)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
