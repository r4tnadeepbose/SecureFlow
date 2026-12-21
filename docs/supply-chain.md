# Supply Chain Notes

## Controls Present
- **Action pinning:** GitHub Actions pinned to full commit SHAs; enforced by `scripts/check_action_pins.py` in CI.
- **SBOM:** Trivy generates CycloneDX SBOM (`sbom.cdx.json`) for the built image in CI.
- **Image scan:** Trivy image vulnerability scan runs in CI (`trivy-image-results.json`).
- **Signing:** Cosign keyless signs the SBOM blob on non-PR runs (`sbom.cdx.bundle`) using GitHub OIDC.

## Verify SBOM Bundle (example)
```bash
cosign verify-blob   --bundle sbom.cdx.bundle   --certificate-oidc-issuer https://token.actions.githubusercontent.com   --certificate-identity-regexp "https://github.com/r4tnadeepbose/SecureFlow/.*"   sbom.cdx.json
```

## Limitations
- No production registry promotion policy is enforced.
- Verification is documented; automated verify step can be added where OIDC identity is available.
- Dependency updates should be managed via Dependabot.
