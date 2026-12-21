# Checkov — IaC Security

## Problem

Terraform can deploy insecure infrastructure without warnings:
- Public S3 buckets
- SSH open to the internet
- No encryption

## What Is Checkov?

Checkov scans Terraform code for security misconfigurations **BEFORE** infrastructure is deployed.

## Step 1: Install Checkov

```bash
pip install checkov
```

Verify:
```bash
checkov --version
```

## Step 2: Create Insecure Terraform Code

See `03-IaC/terraform/main.tf` (INSECURE ON PURPOSE):
- Public S3 bucket with `acl = "public-read"`
- S3 bucket without encryption / versioning / public access block
- Wildcard IAM policy (`Action: "*"`, `Resource: "*"`)
- Security group allowing all traffic (0.0.0.0/0)
- Unencrypted RDS

## Step 3: Scan with Checkov

```bash
checkov -d 03-IaC/terraform/
# or using the checkov.yaml config:
checkov -d 03-IaC/terraform/ -c 03-IaC/terraform/checkov.yaml
```

### What You Should See

❌ Public S3 bucket  
❌ SSH open to 0.0.0.0/0  
❌ Unencrypted RDS  
❌ Wildcard IAM  

Terraform did NOT warn you. Checkov did.

## Step 4: Fix the Terraform Code

See `03-IaC/terraform/secure-main.tf`:
- `aws_s3_bucket_public_access_block` with all blocks = true
- Server-side encryption (AES256)
- Restricted security group (HTTPS 443 from internal VPC only)
- `storage_encrypted = true`, `publicly_accessible = false`

## Step 5: Re-Scan

```bash
checkov -d 03-IaC/terraform/
```

✅ No critical findings.

## Key Takeaway

Terraform builds infrastructure. Checkov secures it before deployment.

SecureFlow runs Checkov in CI on every push/PR via `07-DevSecOps-Pipeline/.github/workflows/ci-security.yml` (`iac-scan` job).
