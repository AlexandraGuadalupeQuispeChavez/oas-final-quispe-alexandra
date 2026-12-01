# AWS Academy: usar LabRole existente en lugar de crear roles IAM propios
data "aws_iam_role" "lab_role" {
  name = "LabRole"
}

# Security Group de nodos (referenciado por RDS)
resource "aws_security_group" "nodes" {
  name        = "${var.project}-eks-nodes-sg"
  description = "Security group de los nodos EKS"
  vpc_id      = var.vpc_id

  ingress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["10.0.0.0/8"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project}-eks-nodes-sg" }
}

# Clúster EKS usando LabRole
resource "aws_eks_cluster" "main" {
  name     = "${var.project}-cluster"
  role_arn = data.aws_iam_role.lab_role.arn

  vpc_config {
    subnet_ids         = concat(var.private_subnet_ids, var.public_subnet_ids)
    security_group_ids = [aws_security_group.nodes.id]
  }

  tags = { Name = "${var.project}-cluster" }
}

# Node Group usando LabRole
resource "aws_eks_node_group" "main" {
  cluster_name    = aws_eks_cluster.main.name
  node_group_name = "${var.project}-nodes"
  node_role_arn   = data.aws_iam_role.lab_role.arn
  subnet_ids      = var.private_subnet_ids
  instance_types  = [var.node_instance_type]

  scaling_config {
    desired_size = var.node_desired
    min_size     = var.node_min
    max_size     = var.node_max
  }

  tags = { Name = "${var.project}-nodegroup" }
}
