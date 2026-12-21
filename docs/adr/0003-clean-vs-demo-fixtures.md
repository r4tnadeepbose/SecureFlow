# ADR 0003: Separate Clean Paths from Vulnerable Demo Fixtures

## Status
Accepted

## Context
The project needs to demonstrate both vulnerable patterns and a passing secure pipeline. Scanning intentionally vulnerable files in clean paths caused noisy/ambiguous results.

## Decision
Keep intentionally vulnerable examples in `demo/fixtures/` and scan clean paths (`application/`, `terraform/`) for blocking CI gates.

## Consequences
- Clear pass/fail signal for real controls.
- Demo fixtures remain available for training.
- Requires guardrail tests/docs to prevent confusion.
