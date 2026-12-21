# INTENTIONALLY INSECURE - demo/training fixture only.
# Do NOT use in production. Clean baseline: terraform/main.tf

terraform {
  required_version = \">= 1.0\"
  required_providers {
    aws = {
      source  = \"hashicorp/aws\"
      version = \"~> 5.0\"
    }
  }
}

provider \"aws\" {
  region = \"us-east-1\"
}

resource \"aws_s3_bucket\" \"app_assets\" {
  bucket = \"secureflow-demo-public-bucket\"
  acl    = \"public-read\"
}

resource \"aws_security_group\" \"app_sg\" {
  name        = \"secureflow-demo-open-sg\"
  description = \"Intentionally insecure demo SG\"
  vpc_id      = \"vpc-123456\"

  ingress {
    description = \"Open SSH to world (insecure demo)\"
    from_port   = 22
    to_port     = 22
    protocol    = \"tcp\"
    cidr_blocks = [\"0.0.0.0/0\"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = \"-1\"
    cidr_blocks = [\"0.0.0.0/0\"]
  }
}
