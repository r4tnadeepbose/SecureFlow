# SecureFlow - Terraform (IaC Security Demo)
# Day 3: Checkov scans Terraform BEFORE deployment.
#
# main.tf is INSECURE ON PURPOSE (Checkov target).
# secure-main.tf is the FIXED version.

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
# INSECURE: Public S3 bucket (Checkov: CKV_AWS_20, CKV_AWS_21)
# -----------------------------------------------------------------------
resource "aws_s3_bucket" "public_bucket" {
  bucket = "devsecops-public-demo-${random_id.suffix.hex}"
  acl    = "public-read"          # Checkov: publicly accessible S3 bucket
}

resource "aws_s3_bucket_policy" "allow_public" {
  bucket = aws_s3_bucket.public_bucket.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = "*"
      Action    = "s3:GetObject"
      Resource  = "${aws_s3_bucket.public_bucket.arn}/*"
    }]
  })
}

resource "random_id" "suffix" {
  byte_length = 4
}

# -----------------------------------------------------------------------
# INSECURE: S3 bucket without encryption / versioning / public access block
# -----------------------------------------------------------------------
resource "aws_s3_bucket" "logs" {
  bucket = "devsecops-logs-${random_id.suffix.hex}"
  # No server-side encryption (Checkov CKV_AWS_21)
  # No versioning (Checkov)
  # No public access block (Checkov CKV_AWS_20)
}

# -----------------------------------------------------------------------
# INSECURE: Overly permissive IAM policy (wildcard action/resource)
# -----------------------------------------------------------------------
resource "aws_iam_policy" "broad_policy" {
  name        = "devsecops-broad-access"
  path        = "/"
  description = "Broad access policy (demo)"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "*"
      Resource = "*"
    }]
  })
}

# -----------------------------------------------------------------------
# INSECURE: Security group allowing all traffic (Checkov CKV_AWS_29)
# -----------------------------------------------------------------------
resource "aws_security_group" "app_sg" {
  name        = "devsecops-app-sg"
  description = "Allow all inbound traffic (demo)"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "Allow all inbound"
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# -----------------------------------------------------------------------
# INSECURE: Unencrypted RDS (Checkov CKV_AWS_45)
# -----------------------------------------------------------------------
resource "aws_db_instance" "app_db" {
  identifier       = "devsecops-db"
  instance_class   = "db.t3.micro"
  engine           = "postgres"
  engine_version   = "13"
  username         = var.db_username
  password         = var.db_password
  allocated_storage = 20
  skip_final_snapshot = true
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

output "bucket_name" {
  value = aws_s3_bucket.public_bucket.id
}
