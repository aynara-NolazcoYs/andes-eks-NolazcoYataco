output "cluster_name" {
  value = module.eks.cluster_name
}

output "configure_kubectl" {
  value = "aws eks update-kubeconfig --region ${var.aws_region} --name ${module.eks.cluster_name}"
}

output "vpc_id" {
  value = module.vpc.vpc_id
}

output "private_subnet_ids" {
  value = module.vpc.private_subnets
}

output "frontend_ecr_url" {
  value = aws_ecr_repository.frontend.repository_url
}

output "api_ecr_url" {
  value = aws_ecr_repository.api.repository_url
}

output "github_actions_role_arn" {
  description = "IAM role ARN for the GitHub Actions OIDC deployment"
  value       = length(aws_iam_role.github_actions) > 0 ? aws_iam_role.github_actions[0].arn : null
}
