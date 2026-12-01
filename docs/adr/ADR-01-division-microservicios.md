# ADR-01 · División de microservicios

**Fecha:** 2026-11-28  
**Estado:** Aceptado

---

## Contexto

EthiAudit necesita gestionar tres conceptos con ciclos de vida distintos: las auditorías (objetos de larga duración), las vulnerabilidades (creadas durante la auditoría) y las remediaciones (gestionadas principalmente por el cliente). Debíamos decidir cuántos microservicios crear y dónde poner las fronteras.

## Opciones evaluadas

| Opción | Descripción | Ventaja | Desventaja |
|--------|-------------|---------|------------|
| A | Un solo servicio monolítico | Simple de desplegar | No cumple el mínimo de 3 microservicios; acoplamiento total |
| B | 3 servicios: auditorias, vulnerabilidades, remediacion | Responsabilidad única; fronteras claras por dominio | Requiere comunicación entre servicios |
| C | 4 servicios (separar notificaciones) | Mayor separación | Complejidad innecesaria para el alcance de la práctica |

## Decisión

**Opción B**: tres microservicios alineados con los tres dominios del negocio.

- `auditorias-service`: ciclo de vida de las auditorías.
- `vulnerabilidades-service`: registro y clasificación de hallazgos.
- `remediacion-service`: seguimiento de corrección y notificaciones vía SNS.

## Consecuencias

- Cada servicio tiene su propia tabla en RDS y no accede directamente a los datos de los otros (cumple el mínimo obligatorio).
- Se requiere al menos una llamada HTTP entre servicios (CU-02 y CU-04), que se resuelve a través del Service de Kubernetes.
- El frontend consulta los tres servicios a través de un único ALB Ingress con rutas `/api/auditorias`, `/api/vulnerabilidades` y `/api/remediaciones`.

## Costo

Ningún costo adicional frente a las otras opciones; los tres servicios corren en los mismos 2 nodos `t3.small`.
