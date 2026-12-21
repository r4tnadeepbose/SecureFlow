# Day 1: Shift Left

## Concept

**Shift Left** means moving security activities earlier in the software development lifecycle — from production (right) back to the developer's laptop and the first git commit (left).

Why? The cost of fixing a vulnerability grows exponentially the later it is found:

```
Commit   <   Build   <   PR   <   Staging   <   Production
  $          $$         $$$      $$$$        $$$$$$
```

## How SecureFlow Shifts Left

| Stage | Tool | When it runs |
|-------|------|--------------|
| Commit | Native pre-commit hook + Gitleaks | Before a commit is created |
| Commit | `.pre-commit-config.yaml` (gitleaks hook) | Every `git commit` |
| Push/PR | GitHub Actions: Gitleaks, Semgrep, SonarQube, Checkov | On every PR and push |
| Build | Trivy FS (SCA), Trivy image | During image build |
| Deploy | K8s Admission Controller, Kyverno | Before pod admission |
| Runtime | Prometheus, Grafana, NetworkPolicy | Shield right in production |

## Benefit

Finding a hardcoded AWS key at pre-commit time costs **zero** to fix. Finding it in production after a breach costs millions.
