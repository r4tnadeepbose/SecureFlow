# SecureFlow - HashiCorp Vault configuration
# Day 3: Secrets management with Vault.
# Replaces long-lived credentials, .env files, and hardcoded tokens.

listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_disable = true   # Enable TLS in production
}

storage "file" {
  path = "/vault/data"
}

ui = true

default_lease_ttl = "168h"
max_lease_ttl     = "720h"

# Example: AWS secrets engine mount (enable via `vault secrets enable aws`)
# Example: Kubernetes auth method (enable via `vault auth enable kubernetes`)
