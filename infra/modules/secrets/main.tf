resource "aws_secretsmanager_secret" "db_credentials" {
  name                    = "${var.project}/db-credentials"
  recovery_window_in_days = 0   # permite borrar inmediatamente con terraform destroy
  tags                    = { Name = "${var.project}-db-credentials" }
}

resource "aws_secretsmanager_secret_version" "db_credentials" {
  secret_id = aws_secretsmanager_secret.db_credentials.id
  secret_string = jsonencode({
    host     = var.db_host
    port     = "5432"
    dbname   = var.db_name
    username = var.db_username
    password = var.db_password
  })
}
