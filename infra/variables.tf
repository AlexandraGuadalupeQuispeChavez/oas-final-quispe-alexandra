variable "aws_region" {
  description = "Región AWS"
  type        = string
  default     = "us-east-1"
}

variable "project" {
  description = "Nombre del proyecto (prefijo para recursos)"
  type        = string
  default     = "ethiaudit"
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}

variable "availability_zones" {
  type    = list(string)
  default = ["us-east-1a", "us-east-1b"]
}

variable "microservices" {
  description = "Lista de microservicios con repositorio ECR"
  type        = list(string)
  default     = ["auditorias-service", "vulnerabilidades-service", "remediacion-service"]
}

variable "db_name" {
  type    = string
  default = "ethiaudit"
}

variable "db_username" {
  type    = string
  default = "ethiadmin"
}

variable "db_password" {
  description = "Contraseña RDS — suministrar vía variable de entorno TF_VAR_db_password"
  type        = string
  sensitive   = true
}

variable "node_instance_type" {
  type    = string
  default = "t3.small"
}

variable "node_desired" {
  type    = number
  default = 2
}

variable "node_min" {
  type    = number
  default = 1
}

variable "node_max" {
  type    = number
  default = 3
}

variable "alert_email" {
  description = "Correo para recibir alarmas de CloudWatch vía SNS"
  type        = string
}
