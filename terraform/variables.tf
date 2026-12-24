variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  default     = "ap-southeast-2"
}

variable "aws_account_id" {
  description = "Expected AWS account ID"
  type        = string
}

variable "environment" {
  description = "Application environment"
  type        = string
  default     = "dev"
}

variable "ecr_repository_name" {
  description = "ECR repository name"
  type        = string
  default     = "insightforge-agent"
}

variable "agentcore_runtime_name" {
  description = "AgentCore runtime name"
  type        = string
  default     = "insightforge_agent"
}

variable "agentcore_execution_role_arn" {
  description = "Existing AgentCore execution role ARN"
  type        = string
}

variable "app_secret_name" {
  description = "Secrets Manager secret name"
  type        = string
  default     = "insightforge/dev/api-keys"
}

variable "image_tag" {
  description = "Unique tag of the Docker image"
  type        = string
}

variable "image_retention_count" {
  description = "Number of recent ECR images to retain"
  type        = number
  default     = 5
}

variable "app_environment" {
  description = "Non-sensitive application environment variables"
  type        = map(string)

  default = {
    APP_ENV                = "development"
    DEBUG                  = "false"
    EXECUTION_MODE         = "local"
    LLM_PROVIDER           = "gemini"
    GEMINI_MODEL           = "gemini-3.5-flash-lite"
    TAVILY_MAX_RESULTS     = "5"
    MAX_RESEARCH_TASKS     = "5"
    MAX_RESEARCH_REVISIONS = "2"
  }
}