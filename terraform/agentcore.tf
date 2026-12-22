resource "aws_bedrockagentcore_agent_runtime" "insightforge" {

  agent_runtime_name = var.agentcore_runtime_name

  description = "InsightForge Multi-Agent Business Intelligence Runtime"

  role_arn = var.agentcore_execution_role_arn

  agent_runtime_artifact {
    container_configuration {
      container_uri = "${aws_ecr_repository.insightforge.repository_url}:${var.image_tag}"
    }
  }

  network_configuration {
    network_mode = "PUBLIC"
  }

  protocol_configuration {
    server_protocol = "HTTP"
  }

  environment_variables = merge(
    var.app_environment,
    {
      AWS_REGION         = var.aws_region
      AWS_DEFAULT_REGION = var.aws_region
      SECRET_SOURCE      = "aws"
      APP_SECRET_NAME    = var.app_secret_name
    }
  )
}