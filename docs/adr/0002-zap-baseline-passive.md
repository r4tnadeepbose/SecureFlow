# ADR 0002: ZAP Baseline (Passive) for DAST Demo

## Status
Accepted

## Context
Active DAST can be invasive and requires careful scope/auth configuration. This repo is a local demo, not a production-authorized target.

## Decision
Use OWASP ZAP Baseline (passive) scans against local staging/kind deployments and label results as passive baseline.

## Consequences
- Safe, reproducible evidence.
- No false claim of full DAST coverage.
- Authenticated/active scans are future work for a controlled environment.
