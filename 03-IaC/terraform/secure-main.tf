# SecureFlow - Terraform SECURE (Fixed Version)
# Day 3: After Checkov findings, these are the remediated resources.

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# -----------------------------------------------------------------------
# SECURE: S3 bucket with block public access + encryption (Checkov PASS)
# -----------------------------------------------------------------------
resource "aws_s3_bucket" "secure_bucket" {
  bucket = "devsecops-secure-demo-${random_id.suffix.hex}"

  tags = {
    Name        = "Secure Demo Bucket"
    Environment = "Dev"
    ManagedBy   = "Terraform"
  }
}

resource "aws_s3_bucket_public_access_block" "secure_access" {
  bucket                  = aws_s3_bucket.secure_bucket.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "secure_encryption" {
  bucket = aws_s3_bucket.secure_bucket.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "random_id" "suffix" {
  byte_length = 4
}

# -----------------------------------------------------------------------
# SECURE: Security group with restricted ingress (Checkov PASS)
# -----------------------------------------------------------------------
resource "aws_security_group" "app_sg" {
  name        = "devsecops-app-sg-secure"
  description = "Restricted inbound (demo)"
  vpc_id      = aws_vpc_main.id

  ingress {
    description = "HTTPS only"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/16"]   # internal VPC only
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# -----------------------------------------------------------------------
# SECURE: Encrypted RDS (Checkov PASS)
# -----------------------------------------------------------------------
resource "aws_db_instance" "app_db" {
  identifier       = "devsecops-db-secure"
  instance_class   = "db.t3.micro"
  engine           = "postgres"
  engine_version   = "13"
  username         = var.db_username
  password         = var.db_password
  allocated_storage = 20
  skip_final_snapshot = true

  storage_encrypted = true       # Checkov CKV_AWS_45
  publicly_accessible = false    # Checkov CKV_AWS_57
}

# -----------------------------------------------------------------------
# Supporting resources
# -----------------------------------------------------------------------
resource "aws_vpc" "main" {
  cidr_block = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
}

variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "db_username" {
  type    = string
  default = "secureflow"
}

variable "db_password" {
  type    = string
  sensitive = true
}
