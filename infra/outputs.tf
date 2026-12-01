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

# Frontend S3 se gestiona fuera de Terraform (AWS Academy bloquea
# s3:GetBucketObjectLockConfiguration vía SCP, impidiendo cualquier
# operación del provider v5 sobre buckets S3).
output "frontend_bucket" {
  description = "Bucket S3 del frontend (gestionado manualmente)"
  value       = "ethiaudit-frontend-quispe"
}
