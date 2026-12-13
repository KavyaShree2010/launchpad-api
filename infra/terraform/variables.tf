variable "aws_region" {
  description = "AWS region to deploy into."
  type        = string
  default     = "ap-south-1" # Mumbai
}

variable "project" {
  description = "Name prefix for all resources."
  type        = string
  default     = "launchpad"
}

variable "github_owner" {
  description = "GitHub user that owns the repository (used to trust GitHub Actions)."
  type        = string
  default     = "KavyaShree2010"
}

variable "github_repo" {
  description = "GitHub repository name."
  type        = string
  default     = "launchpad-api"
}

variable "instance_type" {
  description = "EC2 instance size for the API."
  type        = string
  default     = "t3.micro"
}

variable "db_instance_class" {
  description = "RDS instance size."
  type        = string
  default     = "db.t4g.micro"
}

variable "alert_email" {
  description = "Email that receives budget and health alerts."
  type        = string
}

variable "monthly_budget_usd" {
  description = "Send an alert when forecast monthly spend passes this amount."
  type        = number
  default     = 25
}

variable "create_github_oidc_provider" {
  description = "Set to false if this AWS account already has the GitHub OIDC provider."
  type        = bool
  default     = true
}
