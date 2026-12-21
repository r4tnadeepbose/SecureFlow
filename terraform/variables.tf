variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment (staging/production)"
  type        = string
  default     = "staging"
}

variable "db_username" {
  description = "Database username"
  type        = string
  default     = "secureflow"
}

variable "db_password" {
  description = "Database password"
  type        = string
  sensitive   = true
  # In production: provide via Vault or CI secret, never here.
  default     = "change-me-in-vault"
}
