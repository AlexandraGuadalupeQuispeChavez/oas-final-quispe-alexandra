# ADR-02 · Base de datos y distribución de datos

**Fecha:** 2026-11-28  
**Estado:** Aceptado

---

## Contexto

Cada microservicio necesita persistencia. Había que decidir el motor de base de datos, el tipo de instancia RDS y cómo distribuir los datos entre los tres servicios respetando la regla de que ningún microservicio lee directamente los datos de otro.

## Opciones evaluadas

| Opción | Descripción | Ventaja | Desventaja |
|--------|-------------|---------|------------|
| A | PostgreSQL en RDS, una instancia con 3 esquemas | Elegible en Free Tier; un solo endpoint; menor costo | Riesgo teórico de cruce de esquemas (mitigado por usuario propio por servicio) |
| B | MySQL en RDS, una instancia con 3 bases de datos | Compatible con Free Tier | PostgreSQL tiene mejor soporte en el ecosistema Python/Node |
| C | 3 instancias RDS separadas | Aislamiento total | Triplica el costo; innecesario para el alcance |

## Decisión

**Opción A**: PostgreSQL 15 en una instancia `db.t4g.micro` (20 GB `gp3`, Single-AZ), con un esquema separado por microservicio y un usuario de base de datos propio por cada uno.

- Esquema `auditorias` → usuario `svc_auditorias`
- Esquema `vulnerabilidades` → usuario `svc_vulnerabilidades`
- Esquema `remediaciones` → usuario `svc_remediacion`

Las credenciales se almacenan en AWS Secrets Manager y se inyectan al pod vía External Secrets Operator (IRSA).

## Consecuencias

- Cumple el mínimo obligatorio: cada microservicio es dueño de sus propias tablas.
- El security group de RDS solo acepta conexiones desde el security group de los nodos EKS (puerto 5432).
- La instancia es Single-AZ para mantenerse dentro del Free Tier; en producción real se usaría Multi-AZ.

## Costo

`db.t4g.micro` + 20 GB `gp3` ≈ **$15/mes** encendida 24/7. En sesiones de 4 horas: < $0.10 por sesión.
