output "ecr_repository_name" {
  description = "ECR repository name"
  value       = aws_ecr_repository.insightforge.name
}

output "ecr_repository_url" {
  description = "ECR repository URL"
  value       = aws_ecr_repository.insightforge.repository_url
}

output "agentcore_runtime_arn" {
  description = "AgentCore runtime ARN"
  value       = aws_bedrockagentcore_agent_runtime.insightforge.agent_runtime_arn
}

output "agentcore_runtime_id" {
  description = "AgentCore runtime ID"
  value       = aws_bedrockagentcore_agent_runtime.insightforge.agent_runtime_id
}

output "agentcore_runtime_version" {
  description = "Current AgentCore runtime version"
  value       = aws_bedrockagentcore_agent_runtime.insightforge.agent_runtime_version
}

output "deployed_image_uri" {
  description = "Deployed Docker image URI"
  value       = "${aws_ecr_repository.insightforge.repository_url}:${var.image_tag}"
}