resource "aws_ecr_repository" "insightforge" {

  name                 = var.ecr_repository_name
  image_tag_mutability = "IMMUTABLE"

  force_delete = false

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "AES256"
  }
}


resource "aws_ecr_lifecycle_policy" "insightforge" {

  repository = aws_ecr_repository.insightforge.name

  policy = jsonencode({
    rules = [
      {
        rulePriority = 1

        description = "Retain the latest ${var.image_retention_count} images"

        selection = {
          tagStatus   = "any"
          countType   = "imageCountMoreThan"
          countNumber = var.image_retention_count
        }

        action = {
          type = "expire"
        }
      }
    ]
  })
}