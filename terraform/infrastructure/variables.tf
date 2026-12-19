variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  default     = "us-east-1"
}

variable "aws_account_id" {
  description = "Expected AWS sandbox account ID"
  type        = string
}

variable "project_name" {
  description = "InsightForge project name"
  type        = string
  default     = "insightforge"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "sandbox"
}