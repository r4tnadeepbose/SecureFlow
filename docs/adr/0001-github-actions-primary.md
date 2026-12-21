# ADR 0001: GitHub Actions as Primary CI

## Status
Accepted

## Context
The project needs a reliable, no-cost CI path that runs on every PR/push and enforces security gates.

## Decision
Use GitHub Actions as the primary CI/CD security pipeline. Keep local scripts for developer runs. Remove unproven Jenkins demo artifacts to avoid drift.

## Consequences
- Single source of truth for automated checks.
- Easier reviewer verification (public run history).
- No local Jenkins maintenance burden.
