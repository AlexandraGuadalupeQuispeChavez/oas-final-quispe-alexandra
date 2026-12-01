# Caso de Negocio — EthiAudit

## Problema y usuarios

Las empresas medianas necesitan auditar periódicamente su seguridad informática, pero carecen de una plataforma centralizada para registrar los objetivos de auditoría, documentar las vulnerabilidades encontradas y hacer seguimiento de su corrección.

**EthiAudit** es una plataforma web que permite a equipos de seguridad (pentesters, auditores y responsables TI) gestionar el ciclo completo de una auditoría de hacking ético: desde la definición del objetivo hasta la confirmación de que la vulnerabilidad fue corregida.

**Usuarios del sistema:**
- **Auditor de seguridad**: crea auditorías, registra vulnerabilidades y sube evidencias.
- **Responsable TI / cliente**: consulta el estado de remediación y recibe notificaciones.
- **Administrador**: gestiona usuarios y configuración global.

---

## Casos de uso

| # | Nombre | Descripción | Microservicios involucrados |
|---|--------|-------------|----------------------------|
| CU-01 | Crear auditoría | El auditor registra un nuevo objetivo de auditoría con nombre, alcance, fecha de inicio y estado. | `auditorias-service` |
| CU-02 | Registrar vulnerabilidad | El auditor documenta una vulnerabilidad encontrada (título, severidad, descripción, CVE opcional) asociada a una auditoría. | `vulnerabilidades-service` → `auditorias-service` |
| CU-03 | Consultar reporte de vulnerabilidades | El responsable TI consulta todas las vulnerabilidades de una auditoría con su estado actual. | `vulnerabilidades-service` |
| CU-04 | Actualizar estado de remediación | El responsable TI marca una vulnerabilidad como "en proceso" o "corregida" y el sistema envía una notificación. | `remediacion-service` → `vulnerabilidades-service` |
| CU-05 | Recibir notificación de remediación | El auditor recibe un aviso cuando el cliente actualiza el estado de una vulnerabilidad. | `remediacion-service` (SNS) |

---

## Tabla de microservicios

| Microservicio | Responsabilidad | Endpoints principales | Datos que maneja |
|---|---|---|---|
| `auditorias-service` | Gestión de objetivos y auditorías | `GET /api/auditorias`, `POST /api/auditorias`, `GET /api/auditorias/{id}`, `PUT /api/auditorias/{id}`, `GET /health` | Tabla `auditorias` (id, nombre, alcance, estado, fecha_inicio, fecha_fin) |
| `vulnerabilidades-service` | Registro y clasificación de vulnerabilidades | `GET /api/vulnerabilidades`, `POST /api/vulnerabilidades`, `GET /api/vulnerabilidades/{id}`, `GET /api/vulnerabilidades/auditoria/{id}`, `GET /health` | Tabla `vulnerabilidades` (id, auditoria_id, titulo, severidad, descripcion, cve, estado) |
| `remediacion-service` | Seguimiento y notificaciones de remediación | `GET /api/remediaciones`, `POST /api/remediaciones`, `PUT /api/remediaciones/{id}`, `GET /health` | Tabla `remediaciones` (id, vulnerabilidad_id, estado, comentario, fecha_actualizacion) |

---

## Comunicación entre microservicios

- `vulnerabilidades-service` llama a `auditorias-service` vía su Kubernetes Service (`http://auditorias-service:8081`) para validar que la auditoría existe antes de registrar una vulnerabilidad.
- `remediacion-service` llama a `vulnerabilidades-service` vía su Kubernetes Service (`http://vulnerabilidades-service:8082`) para obtener los datos de la vulnerabilidad al actualizar su estado.
