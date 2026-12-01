terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket  = "ethiaudit-tfstate-quispe"
    key     = "ethiaudit/terraform.tfstate"
    region  = "us-east-1"
    encrypt = true
    # use_lockfile no soportado en AWS Academy (SCP bloquea DynamoDB y object lock)
  }
}

provider "aws" {
  region = var.aws_region
  default_tags {
    tags = {
      Proyecto = "AP10"
      Alumno   = "Quispe-Alexandra"
    }
  }
}

# ── Módulos ───────────────────────────────────────────────────────────────────

module "vpc" {
  source             = "./modules/vpc"
  project            = var.project
  vpc_cidr           = var.vpc_cidr
  availability_zones = var.availability_zones
}

module "ecr" {
  source   = "./modules/ecr"
  project  = var.project
  services = var.microservices
}

module "rds" {
  source             = "./modules/rds"
  project            = var.project
  vpc_id             = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnet_ids
  eks_node_sg_id     = module.eks.node_security_group_id
  db_name            = var.db_name
  db_username        = var.db_username
  db_password        = var.db_password
}

module "secrets" {
  source      = "./modules/secrets"
  project     = var.project
  db_host     = module.rds.db_endpoint
  db_name     = var.db_name
  db_username = var.db_username
  db_password = var.db_password
}

module "eks" {
  source             = "./modules/eks"
  project            = var.project
  vpc_id             = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnet_ids
  public_subnet_ids  = module.vpc.public_subnet_ids
  node_instance_type = var.node_instance_type
  node_desired       = var.node_desired
  node_min           = var.node_min
  node_max           = var.node_max
}

module "monitoring" {
  source      = "./modules/monitoring"
  project     = var.project
  alert_email = var.alert_email
  alb_arn     = module.eks.alb_arn
  rds_id      = module.rds.db_instance_id
}
