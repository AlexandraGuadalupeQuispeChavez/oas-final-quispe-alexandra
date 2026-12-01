output "cluster_name" {
  value = aws_eks_cluster.main.name
}

output "cluster_endpoint" {
  value = aws_eks_cluster.main.endpoint
}

output "node_security_group_id" {
  value = aws_security_group.nodes.id
}

# El ALB lo crea el AWS Load Balancer Controller después del despliegue k8s
output "alb_arn" {
  value = ""
}
