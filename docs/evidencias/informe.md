# Informe de Implementación — EthiAudit
## Proyecto Final — Arquitectura Orientada a Servicios (AP10)

**Alumna:** Quispe Chávez, Alexandra Guadalupe  
**Institución:** Instituto de Educación Superior Tecnológico Valle Grande  
**Curso:** Arquitectura Orientada a Servicios  
**Fecha de entrega:** Diciembre 2026  
**Repositorio:** https://github.com/AlexandraGuadalupeQuispeChavez/oas-final-quispe-alexandra  
**Video de demostración:** https://drive.google.com/file/d/1kGZLmR9FyCOUEUDudxWEKtos8zqo6PwR/view?usp=sharing  
**Diagrama de arquitectura:** https://mermaid.ai/d/0d3eed3f-5968-4e4a-8336-d106f5b9ed19

---

## 1. Descripción del Proyecto

**EthiAudit** es una plataforma web orientada a equipos de seguridad informática que permite gestionar el ciclo completo de una auditoría de hacking ético. El sistema abarca desde el registro del objetivo de auditoría hasta el seguimiento de la corrección de vulnerabilidades encontradas, con notificaciones automáticas vía correo electrónico cuando se actualiza el estado de una remediación.

La solución fue diseñada e implementada siguiendo una **arquitectura de microservicios** desplegada sobre infraestructura cloud en AWS, utilizando contenedores Docker orquestados con Kubernetes (EKS), base de datos relacional administrada (RDS PostgreSQL), y recursos gestionados completamente con infraestructura como código (Terraform).

### 1.1 Usuarios del Sistema

| Rol | Responsabilidad |
|-----|----------------|
| Auditor de seguridad | Crea auditorías, registra vulnerabilidades y sube evidencias |
| Responsable TI / Cliente | Consulta el estado de remediación y recibe notificaciones |
| Administrador | Gestiona usuarios y configuración global del sistema |

---

## 2. Arquitectura de Microservicios

El sistema está compuesto por tres microservicios independientes, cada uno con su propia base de datos (esquema separado en PostgreSQL) y expuestos a través de un Application Load Balancer:

| Microservicio | Puerto | Esquema DB | Responsabilidad |
|---------------|--------|------------|-----------------|
| `auditorias-service` | 8081 | `auditorias` | Gestión de objetivos y auditorías de seguridad |
| `vulnerabilidades-service` | 8082 | `vulnerabilidades` | Registro y clasificación de vulnerabilidades |
| `remediacion-service` | 8083 | `remediaciones` | Seguimiento de remediación y notificaciones SNS |

### 2.1 Comunicación entre Microservicios

Los servicios se comunican internamente a través de los Kubernetes Services (DNS interno del clúster):

- `vulnerabilidades-service` → llama a `auditorias-service` para validar que la auditoría existe antes de registrar una vulnerabilidad nueva.
- `remediacion-service` → llama a `vulnerabilidades-service` para obtener los datos de la vulnerabilidad al actualizar su estado, y publica una notificación en Amazon SNS.

---

## 3. Infraestructura Cloud en AWS

Toda la infraestructura fue aprovisionada con **Terraform** siguiendo el principio de infraestructura como código. Se organizó en módulos reutilizables:

| Módulo Terraform | Recursos creados |
|-----------------|-----------------|
| `vpc` | VPC `ethiaudit-vpc`, 2 subredes públicas, 2 subredes privadas, Internet Gateway, NAT Gateway, tablas de enrutamiento |
| `eks` | Clúster EKS `ethiaudit-cluster`, Node Group con 2 instancias `t3.medium`, Security Groups |
| `rds` | Instancia RDS PostgreSQL 15 `ethiaudit-db`, Subnet Group, Security Group (acceso solo desde EKS) |
| `ecr` | 3 repositorios ECR con política de limpieza automática de imágenes antiguas |
| `secrets` | Secret `ethiaudit/db-credentials` en AWS Secrets Manager |
| `monitoring` | SNS Topic `ethiaudit-alerts`, 2 alarmas CloudWatch (CPU RDS + errores 5XX ALB) |
| `frontend` | Bucket S3 `ethiaudit-frontend-quispe` con website estático habilitado |

### 3.1 Decisiones de Diseño (ADRs)

Se documentaron tres Architectural Decision Records (ADRs) que justifican las decisiones más importantes:

- **ADR-01:** División en microservicios por dominio de negocio (auditorías, vulnerabilidades, remediación).
- **ADR-02:** Uso de PostgreSQL con esquemas separados por servicio en lugar de bases de datos independientes, para optimizar costos en el entorno académico.
- **ADR-03:** Pipeline CI/CD con GitHub Actions usando credenciales directas de AWS Academy.

---

## 4. Evidencias de Implementación

### 4.1 Fase 1 — Credenciales y Acceso AWS

**Evidencia:** `01-credenciales-activas.png`

Se verificó el acceso a la cuenta AWS Academy mediante el comando `aws sts get-caller-identity`, confirmando el Account ID `767397927441` y el rol `voclabs` asignado a la alumna.

---

### 4.2 Fase 2 — Infraestructura con Terraform

**Evidencia:** `02-terraform-apply-outputs.png`

Se ejecutó `terraform apply` desde la carpeta `infra/` del proyecto. El proceso tardó aproximadamente 15 minutos en completarse por la creación del clúster EKS y la instancia RDS. Los outputs generados fueron:

```
eks_cluster_name   = "ethiaudit-cluster"
frontend_bucket    = "ethiaudit-frontend-quispe"
ecr_repositories   = {
  auditorias-service       = "767397927441.dkr.ecr.us-east-1.amazonaws.com/ethiaudit/auditorias-service"
  remediacion-service      = "767397927441.dkr.ecr.us-east-1.amazonaws.com/ethiaudit/remediacion-service"
  vulnerabilidades-service = "767397927441.dkr.ecr.us-east-1.amazonaws.com/ethiaudit/vulnerabilidades-service"
}
rds_endpoint       = (sensitive)
```

> **Nota:** El módulo `frontend` fue excluido de Terraform porque AWS Academy bloquea las APIs de CloudFront y `s3:GetBucketObjectLockConfiguration` mediante SCPs a nivel de organización. El bucket S3 se gestionó directamente con AWS CLI.

---

### 4.3 Fase 3 — Clúster EKS

**Evidencias:** `03-nodos-ready.png`, `04-lbc-running.png`

Se configuró `kubectl` para conectarse al clúster con:

```bash
aws eks update-kubeconfig --region us-east-1 --name ethiaudit-cluster
```

El clúster quedó con 2 nodos worker en estado `Ready`:

```
NAME                          STATUS   ROLES    AGE   VERSION
ip-10-0-10-126.ec2.internal   Ready    <none>   ...   v1.37.1-eks-9adbfea
ip-10-0-11-173.ec2.internal   Ready    <none>   ...   v1.37.1-eks-9adbfea
```

Se instaló el **AWS Load Balancer Controller** con Helm, configurado con el VPC ID y la región explícitos para resolver la limitación de IMDSv2 en AWS Academy. Las credenciales AWS se inyectaron como secret de Kubernetes (`aws-creds`) dado que IRSA (IAM Roles for Service Accounts) no está soportado en el entorno académico.

---

### 4.4 Fase 4 — Imágenes Docker en ECR

**Evidencia:** `05-ecr-imagenes-pusheadas.png`

Se construyeron y subieron las imágenes de los 3 microservicios al registro ECR privado. Cada imagen usa Python 3.12-slim con un build multi-stage para reducir el tamaño final. Las imágenes fueron etiquetadas como `v1.0.0`:

| Repositorio | Tag | Digest |
|-------------|-----|--------|
| `ethiaudit/auditorias-service` | `v1.0.0` | `sha256:7cd0c6dc...` |
| `ethiaudit/vulnerabilidades-service` | `v1.0.0` | `sha256:a5cdc385...` |
| `ethiaudit/remediacion-service` | `v1.0.0` | `sha256:226f44eb...` |

---

### 4.5 Fase 5 — Despliegue en Kubernetes

**Evidencias:** `06-pods-running.png`, `07-ingress-alb-address.png`, `08-datos-en-rds.png`

Se desplegaron los manifiestos Kubernetes en el namespace `ethiaudit`:

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/auditorias-service.yaml
kubectl apply -f k8s/vulnerabilidades-service.yaml
kubectl apply -f k8s/remediacion-service.yaml
kubectl apply -f k8s/ingress.yaml
```

Los 3 pods quedaron en estado `1/1 Running`. El Ingress generó un ALB con la siguiente dirección:

```
k8s-ethiaudi-ethiaudi-cf473eda7b-1434151607.us-east-1.elb.amazonaws.com
```

Se verificó la persistencia de datos conectándose directamente a RDS desde un pod temporal, confirmando los registros en las 3 tablas:

```
     servicio     | registros
------------------+-----------
 AUDITORIAS       |         1
 VULNERABILIDADES |         1
 REMEDIACIONES    |         2
```

---

### 4.6 Fase 6 — Casos de Uso Funcionales

**Evidencias:** `09a-frontend-auditoria.png`, `09b-frontend-vulnerabilidades.png`, `09c-frontend-remediaciones.png`

Se ejecutaron los 3 casos de uso principales del sistema directamente contra el ALB:

**CU-01 — Crear auditoría:**
```json
POST /api/auditorias
{
  "nombre": "Auditoria ISO 27001 - Produccion",
  "alcance": "Sistemas criticos",
  "estado": "en_proceso"
}
```
Respuesta: `201 Created` con `id: 1`

**CU-02 — Registrar vulnerabilidad:**
```json
POST /api/vulnerabilidades
{
  "titulo": "SQL Injection en modulo login",
  "descripcion": "Inyeccion SQL detectada en autenticacion",
  "severidad": "alta",
  "auditoria_id": 1
}
```
Respuesta: `201 Created` con `id: 1`, `estado: "abierta"`

**CU-04 — Crear remediación:**
```json
POST /api/remediaciones
{
  "vulnerabilidad_id": 1,
  "estado": "en_proceso",
  "comentario": "Implementar prepared statements y validacion de entrada"
}
```
Respuesta: `201 Created`. El servicio llamó internamente a `vulnerabilidades-service` para validar la existencia de la vulnerabilidad, y publicó una notificación en SNS.

---

### 4.7 Fase 7 — Monitoreo y Escalabilidad

**Evidencias:** `10-hpa-monitoreo.png`, `17-sns-subscription-confirmed.png`

Se configuró un **Horizontal Pod Autoscaler (HPA)** para `auditorias-service` que escala automáticamente entre 1 y 5 réplicas cuando el uso de CPU supera el 60%.

Se configuraron 2 alarmas en **CloudWatch**:
- `ethiaudit-alb-5xx-errors`: se activa cuando el ALB registra más de 5 errores HTTP 5XX en 2 minutos.
- `ethiaudit-rds-cpu-high`: se activa cuando la CPU de RDS supera el 80% durante 4 minutos.

Ambas alarmas envían notificaciones al topic SNS `ethiaudit-alerts`, que tiene suscripción de correo electrónico confirmada a `alexandra.quispe@vallegrande.edu.pe`.

---

### 4.8 Fase 8 — Consola AWS

**Evidencias:** `11-consola-vpc.png` al `16-consola-ecr.png`

Se verificaron todos los recursos desplegados desde la consola AWS:

| Servicio | Recurso | Estado |
|---------|---------|--------|
| VPC | `ethiaudit-vpc` (10.0.0.0/16) | Activo |
| EKS | `ethiaudit-cluster` | Active |
| RDS | `ethiaudit-db` (PostgreSQL 15, db.t4g.micro) | Available |
| Secrets Manager | `ethiaudit/db-credentials` | Active |
| CloudWatch | 2 alarmas configuradas | OK |
| ECR | 3 repositorios con imágenes `v1.0.0` | Activo |

---

## 5. Pipeline CI/CD

Se configuró un pipeline con **GitHub Actions** (`.github/workflows/deploy.yml`) que se ejecuta automáticamente en cada push a la rama `main`. El pipeline realiza:

1. Build de la imagen Docker de cada microservicio
2. Push a ECR con tag basado en el número de ejecución
3. `kubectl set image` para actualizar el deployment en EKS
4. Verificación del rollout con `kubectl rollout status`

> Las credenciales AWS se almacenan como GitHub Secrets (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, `AWS_ACCOUNT_ID`) y se renuevan cada sesión de AWS Academy.

---

## 6. Limitaciones del Entorno AWS Academy

Durante la implementación se identificaron restricciones impuestas por las SCPs (Service Control Policies) del entorno académico que modificaron el diseño original:

| Restricción | Impacto | Solución aplicada |
|-------------|---------|-------------------|
| `cloudfront:*` bloqueado | No se pudo crear distribución CloudFront | Frontend servido desde S3 website estático |
| `s3:GetBucketObjectLockConfiguration` bloqueado | El provider Terraform v5 falla al leer buckets S3 | Módulo frontend excluido de Terraform |
| IRSA (`AssumeRoleWithWebIdentity`) bloqueado | LBC no podía asumir roles via OIDC | Credenciales inyectadas como Kubernetes Secret |
| Credenciales expiran cada 4 horas | El pipeline CI/CD requiere actualización manual | Secrets de GitHub actualizados en cada sesión |

---

## 7. Enlaces del Proyecto

| Recurso | URL |
|---------|-----|
| 🎥 Video de demostración | [Ver en Google Drive](https://drive.google.com/file/d/1kGZLmR9FyCOUEUDudxWEKtos8zqo6PwR/view?usp=sharing) |
| 📐 Diagrama de arquitectura | [Ver en Mermaid](https://mermaid.ai/d/0d3eed3f-5968-4e4a-8336-d106f5b9ed19) |
| 💻 Repositorio GitHub | [oas-final-quispe-alexandra](https://github.com/AlexandraGuadalupeQuispeChavez/oas-final-quispe-alexandra) |
| 🌐 API Auditorías | http://k8s-ethiaudi-ethiaudi-cf473eda7b-1434151607.us-east-1.elb.amazonaws.com/api/auditorias |
| 🌐 API Vulnerabilidades | http://k8s-ethiaudi-ethiaudi-cf473eda7b-1434151607.us-east-1.elb.amazonaws.com/api/vulnerabilidades |
| 🌐 API Remediaciones | http://k8s-ethiaudi-ethiaudi-cf473eda7b-1434151607.us-east-1.elb.amazonaws.com/api/remediaciones |
| 🗂️ Frontend S3 | http://ethiaudit-frontend-quispe.s3-website-us-east-1.amazonaws.com |

---

## 8. Conclusiones

La implementación de EthiAudit demostró de manera práctica los principios de una arquitectura orientada a servicios desplegada en la nube:

- **Separación de responsabilidades:** Cada microservicio gestiona su propio dominio de negocio con base de datos independiente (esquema separado en PostgreSQL).
- **Comunicación desacoplada:** Los servicios se comunican via HTTP interno (K8s DNS) y eventos asíncronos (SNS), lo que permite escalar o reemplazar un servicio sin afectar a los demás.
- **Infraestructura como código:** La totalidad de los recursos AWS fue definida en Terraform, permitiendo reproducibilidad y versionado de la infraestructura.
- **Observabilidad:** Las alarmas CloudWatch con notificaciones SNS permiten detectar degradación del servicio de forma proactiva.
- **Escalabilidad horizontal:** El HPA garantiza que el servicio de mayor demanda escale automáticamente según la carga.

---

*Documento generado como parte del proyecto final del curso Arquitectura Orientada a Servicios — Valle Grande, 2026.*
