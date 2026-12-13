terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.80"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # State is stored in S3 (bucket created once by scripts/bootstrap-state.sh),
  # with S3-native locking so two applies can't run at the same time.
  # The bucket name is passed at init:  terraform init -backend-config="bucket=<name>"
  backend "s3" {
    key          = "launchpad/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = var.aws_region

  # Every resource gets these tags, so costs are easy to track in the billing console.
  default_tags {
    tags = {
      Project   = "launchpad"
      ManagedBy = "terraform"
      Owner     = var.github_owner
    }
  }
}
