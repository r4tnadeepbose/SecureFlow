#!/usr/bin/env python3
"""
SecureFlow - AWS Secrets Manager integration
============================================

Retrieves runtime secrets from AWS Secrets Manager instead of using
environment variables or hardcoded credentials. Demonstrates the
"Secrets Management" control from the AppSec portfolio brief.

Usage:
    python scripts/secrets-manager.py get --secret-id secureflow/db-password --region us-east-1
    python scripts/secrets-manager.py put --secret-id secureflow/api-token --secret-string "sk_live_..." --region us-east-1

Requires: boto3 (pip install boto3) + AWS credentials via IAM role / OIDC / Vault
"""

import argparse
import json
import sys

try:
    import boto3
    from botocore.exceptions import ClientError
except ImportError:
    print("[secrets-manager] boto3 not installed. Run: pip install boto3", file=sys.stderr)
    sys.exit(2)


def get_client(region):
    return boto3.client("secretsmanager", region_name=region)


def cmd_get(args):
    client = get_client(args.region)
    try:
        resp = client.get_secret_value(SecretId=args.secret_id)
    except ClientError as e:
        print(f"[secrets-manager] Failed to get secret: {e}", file=sys.stderr)
        sys.exit(1)

    if "SecretString" in resp:
        print(resp["SecretString"])
    else:
        import base64
        print(base64.b64decode(resp["SecretBinary"]).decode("utf-8"))


def cmd_put(args):
    client = get_client(args.region)
    try:
        client.create_secret(
            Name=args.secret_id,
            SecretString=args.secret_string,
            Description="SecureFlow runtime secret",
        )
        print(f"[secrets-manager] Created secret: {args.secret_id}")
    except ClientError as e:
        # If it already exists, update it
        if e.response["Error"]["Code"] == "ResourceExistsException":
            client.update_secret(
                SecretId=args.secret_id,
                SecretString=args.secret_string,
            )
            print(f"[secrets-manager] Updated secret: {args.secret_id}")
        else:
            print(f"[secrets-manager] Failed to put secret: {e}", file=sys.stderr)
            sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="AWS Secrets Manager helper for SecureFlow")
    parser.add_argument("--region", default="us-east-1", help="AWS region")
    sub = parser.add_subparsers(dest="command", required=True)

    p_get = sub.add_parser("get", help="Retrieve a secret")
    p_get.add_argument("--secret-id", required=True)
    p_get.set_defaults(func=cmd_get)

    p_put = sub.add_parser("put", help="Create or update a secret")
    p_put.add_argument("--secret-id", required=True)
    p_put.add_argument("--secret-string", required=True)
    p_put.set_defaults(func=cmd_put)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
