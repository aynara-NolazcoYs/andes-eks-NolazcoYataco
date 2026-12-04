variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-2"
}

variable "project" {
  type    = string
  default = "AP7"
}

variable "student" {
  description = "Student identifier used in resource tags"
  type        = string
  default     = "NolazcoYataco"
}

variable "cluster_name" {
  type    = string
  default = "andes-eks-NolazcoYataco"
}

variable "kubernetes_version" {
  type    = string
  default = "1.32"
}

variable "node_instance_type" {
  description = "Use c7i-flex.large or t3.small"
  type        = string
  default     = "t3.small"
}

variable "github_owner" {
  description = "GitHub organization or username allowed to assume the deployment role"
  type        = string
  default     = ""
}

variable "github_repo" {
  description = "GitHub repository name allowed to assume the deployment role"
  type        = string
  default     = ""
}

variable "github_owner_id" {
  description = "Numeric GitHub owner ID used in the OIDC subject"
  type        = string
  default     = "207106717"
}

variable "github_repo_id" {
  description = "Numeric GitHub repository ID used in the OIDC subject"
  type        = string
  default     = "1483001521"
}
