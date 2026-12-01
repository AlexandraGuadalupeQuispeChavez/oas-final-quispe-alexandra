output "db_endpoint" {
  value     = aws_db_instance.postgres.endpoint
  sensitive = true
}

output "db_instance_id" {
  value = aws_db_instance.postgres.id
}
