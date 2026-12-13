# After `terraform apply`, these values go into the GitHub repository's
# Settings -> Secrets and variables -> Actions -> Variables. None of them are secrets.

output "api_url" {
  value = "http://${aws_eip.api.public_ip}"
}

output "github_variables" {
  description = "Repository variables the deploy workflow needs."
  value = {
    AWS_REGION      = var.aws_region
    AWS_ROLE_ARN    = aws_iam_role.github_deploy.arn
    ECR_REPOSITORY  = aws_ecr_repository.api.name
    EC2_INSTANCE_ID = aws_instance.api.id
    APP_URL         = "http://${aws_eip.api.public_ip}"
  }
}
