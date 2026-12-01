# EthiAudit — Plataforma de Hacking Ético y Gestión de Vulnerabilidades

> OAS S13 AP10 · Alexandra Quispe

EthiAudit: gestión de auditorías, vulnerabilidades y remediación sobre Amazon EKS, RDS privado, S3+CloudFront, Terraform e CI/CD con GitHub Actions (OIDC). OAS S13 AP10 · Alexandra Quispe.

---

## Microservicios

| Servicio | Puerto | Responsabilidad |
|---|---|---|
| `auditorias-service` | 8081 | Gestión de objetivos y auditorías de seguridad |
| `vulnerabilidades-service` | 8082 | Registro y clasificación de vulnerabilidades |
| `remediacion-service` | 8083 | Seguimiento y notificaciones de remediación |

---

## Cómo levantar en local (Docker Compose)

```bash
docker compose up --build
```

Accede al frontend en `http://localhost:3000`.  
Las APIs están en `http://localhost:808x/api/...`.

---

## Cómo desplegar en AWS

### Prerrequisitos

- AWS CLI v2 configurado con OIDC / credenciales temporales
- Terraform ≥ 1.10
- kubectl y Helm 3
- Docker

### 1. Backend de estado Terraform

```bash
cd infra/bootstrap
terraform init
terraform apply
```

### 2. Infraestructura principal

```bash
cd infra
terraform init
terraform apply
```

Esto crea: VPC multi-AZ, clúster EKS, RDS PostgreSQL privado, repositorios ECR, bucket S3 + CloudFront, Secrets Manager, SNS y alarmas CloudWatch.

### 3. Despliegue en EKS

```bash
aws eks update-kubeconfig --region us-east-1 --name ethiaudit-cluster
kubectl apply -f k8s/
```

### 4. Verificar

```bash
kubectl get all -n ethiaudit
```

Los casos de uso están disponibles en la URL `*.cloudfront.net` que muestra el output de Terraform.

---

## Cómo destruir todo

```bash
cd infra
terraform destroy
```

Verificar que no queden ALB, NAT Gateway, volúmenes EBS, snapshots de RDS ni distribuciones CloudFront activas.

---

## Video de demostración

> 🎥 [Ver video en Google Drive](https://drive.google.com/file/d/1kGZLmR9FyCOUEUDudxWEKtos8zqo6PwR/view?usp=sharing)

## Diagrama de arquitectura

> 📐 [Ver diagrama en Mermaid](https://mermaid.ai/d/0d3eed3f-5968-4e4a-8336-d106f5b9ed19)

---

## Estructura del repositorio

```
oas-final-quispe-alexandra/
├── services/
│   ├── auditorias-service/
│   ├── vulnerabilidades-service/
│   └── remediacion-service/
├── frontend/
├── docker-compose.yml
├── infra/                   # Terraform
├── k8s/                     # Manifiestos Kubernetes
├── .github/workflows/       # CI/CD GitHub Actions
├── docs/
│   ├── caso.md
│   ├── costos.md
│   ├── arquitectura.drawio
│   ├── arquitectura.png
│   ├── adr/
│   └── informe.pdf
└── README.md
```

---

## Etiquetas AWS

Todos los recursos están etiquetados con:
- `Proyecto=AP10`
- `Alumno=Quispe-Alexandra`
