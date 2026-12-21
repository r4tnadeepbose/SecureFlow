# SecureFlow - Terraform Infrastructure (AWS)
# ============================================================================
# WARNING: This file intentionally contains INSECURE configurations for the
# lab. Checkov is expected to flag them. NEVER apply to a real AWS account.
# ============================================================================

terraform {
  required_version = ">= 1.0"

  # Backend: remote state stored in S3 + DynamoDB locking (production pattern).
  # In the lab we use local state; .tfstate files are gitignored.
  backend "local" {
    path = "terraform/terraform.tfstate"
  }

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
  # Use IAM roles / OIDC instead of long-lived access keys (Vault preferred).
  # default_tags are applied to all resources for cost tracking.
  default_tags {
    tags = {
      Environment = var.environment
      ManagedBy   = "terraform"
      Team        = "platform"
    }
  }
}

# ---------------------------------------------------------------------------
# INTENTIONAL MISCONFIGURATION: Public S3 bucket (Checkov: CKV_AWS_20, CKV_AWS_21)
# ---------------------------------------------------------------------------
resource "aws_s3_bucket" "app_assets" {
  bucket = "secureflow-app-assets-${random_id.suffix.hex}"
  acl    = "public-read"   # Checkov: publicly accessible S3 bucket
}

resource "aws_s3_bucket_policy" "allow_public" {
  bucket = aws_s3_bucket.app_assets.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = "*"
      Action    = "s3:GetObject"
      Resource  = "${aws_s3_bucket.app_assets.arn}/*"
    }]
  })
}

resource "random_id" "suffix" {
  byte_length = 4
}

# ---------------------------------------------------------------------------
# INTENTIONAL MISCONFIGURATION: S3 bucket without encryption / versioning
# ---------------------------------------------------------------------------
resource "aws_s3_bucket" "logs" {
  bucket = "secureflow-logs-${random_id.suffix.hex}"
  # No server-side encryption (Checkov CKV_AWS_21)
  # No versioning (Checkov)
  # No public access block (Checkov CKV_AWS_20)
}

# ---------------------------------------------------------------------------
# INTENTIONAL MISCONFIGURATION: Overly permissive IAM policy (Checkov CKV_AWS_37-ish)
# ---------------------------------------------------------------------------
resource "aws_iam_policy" "broad_policy" {
  name        = "secureflow-broad-access"
  path        = "/"
  description = "Broad access policy (lab demo)"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "*"
      Resource = "*"   # Checkov: wildcard IAM action / resource
    }]
  })
}

# ---------------------------------------------------------------------------
# INTENTIONAL MISCONFIGURATION: Security group allowing all traffic (Checkov CKV_AWS_29)
# ---------------------------------------------------------------------------
resource "aws_security_group" "app_sg" {
  name        = "secureflow-app-sg"
  description = "Allow all inbound traffic (lab demo)"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "Allow all inbound"
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]  # Checkov: unrestricted ingress
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]  # Checkov: unrestricted egress
  }
}

# ---------------------------------------------------------------------------
# INTENTIONAL MISCONFIGURATION: Unencrypted, publicly accessible RDS (Checkov CKV_AWS_45, CKV_AWS_57)
# ---------------------------------------------------------------------------
resource "aws_db_instance" "app_db" {
  identifier       = "secureflow-db"
  instance_class   = "db.t3.micro"
  engine           = "postgres"
  engine_version   = "13"
  username         = var.db_username
  password         = var.db_password            # plaintext in TF (Checkov CKV_AWS_37)
  allocated_storage = 20
  skip_final_snapshot = true
  # storage_encrypted = false (default) -> Checkov: unencrypted RDS
  # publicly_accessible = true (default false, but lab intent) -> Checkov
}

# ---------------------------------------------------------------------------
# Supporting resources
# ---------------------------------------------------------------------------
resource "aws_vpc" "main" {
  cidr_block = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
}

output "bucket_name" {
  value = aws_s3_bucket.app_assets.id
  sensitive = true
}

output "db_endpoint" {
  value = aws_db_instance.app_db.endpoint
  sensitive = true
}
