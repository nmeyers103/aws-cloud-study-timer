variable "aws_region" {
  description = "AWS region to deploy resources"
  type        = string
  default     = "us-west-2"
}

variable "project_name" {
  description = "Prefix name for all AWS resources"
  type        = string
  default     = "cloud-study-timer"
}
