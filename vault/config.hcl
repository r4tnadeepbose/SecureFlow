# SecureFlow - HashiCorp Vault configuration
# Secrets management: replaces long-lived credentials, .env files, and
# hardcoded tokens. Vault is the single source of truth for secrets.

listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_disable = true   # Enable TLS in production
}

storage "file" {
  path = "/vault/data"
}

# UI for dev/demo only
ui = true

# Default lease TTL
default_lease_ttl = "168h"
max_lease_ttl     = "720h"

# Example: AWS secrets engine mount (enable via `vault secrets enable aws`)
# Example: Kubernetes auth method (enable via `vault auth enable kubernetes`)
