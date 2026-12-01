output "cloudfront_url" {
  description = "URL del frontend (CloudFront)"
  value       = module.frontend.cloudfront_domain
}

output "eks_cluster_name" {
  description = "Nombre del clúster EKS"
  value       = module.eks.cluster_name
}

output "rds_endpoint" {
  description = "Endpoint de RDS (privado)"
  value       = module.rds.db_endpoint
  sensitive   = true
}

output "ecr_repositories" {
  description = "URLs de los repositorios ECR"
  value       = module.ecr.repository_urls
}
