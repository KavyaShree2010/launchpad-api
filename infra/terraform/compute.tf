# ECR stores the Docker images; EC2 runs the latest one.

resource "aws_ecr_repository" "api" {
  name                 = var.project
  image_tag_mutability = "MUTABLE"
  force_delete         = true

  image_scanning_configuration {
    scan_on_push = true # vulnerability scan for every image pushed
  }
}

# Keep only the 10 newest images so storage costs stay near zero.
resource "aws_ecr_lifecycle_policy" "api" {
  repository = aws_ecr_repository.api.name
  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Keep the last 10 images"
      selection = {
        tagStatus   = "any"
        countType   = "imageCountMoreThan"
        countNumber = 10
      }
      action = { type = "expire" }
    }]
  })
}

resource "aws_cloudwatch_log_group" "api" {
  name              = "/${var.project}/api"
  retention_in_days = 14
}

# Latest Amazon Linux 2023 image, looked up at apply time.
data "aws_ssm_parameter" "al2023_ami" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

resource "aws_instance" "api" {
  ami                    = data.aws_ssm_parameter.al2023_ami.value
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public[0].id
  vpc_security_group_ids = [aws_security_group.api.id]
  iam_instance_profile   = aws_iam_instance_profile.api.name

  metadata_options {
    http_tokens = "required" # IMDSv2 only (blocks a common credential-theft attack)
  }

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
    encrypted   = true
  }

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    region         = var.aws_region
    project        = var.project
    ecr_registry   = split("/", aws_ecr_repository.api.repository_url)[0]
    ecr_repository = aws_ecr_repository.api.repository_url
    log_group      = aws_cloudwatch_log_group.api.name
  })
  user_data_replace_on_change = true

  tags = { Name = "${var.project}-api" }

  # The database must exist before the app's first start runs migrations.
  depends_on = [aws_db_instance.postgres, aws_ssm_parameter.database_url]
}

# A fixed public IP, so the API URL doesn't change when the instance restarts.
resource "aws_eip" "api" {
  instance = aws_instance.api.id
  domain   = "vpc"
  tags     = { Name = "${var.project}-eip" }
}
