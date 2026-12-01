# Registro de Créditos y Costos — EthiAudit

## Sesiones en AWS

| Sesión | Fecha | Horas encendido | Créditos al inicio (USD) | Créditos al final (USD) | Consumo (USD) | Notas |
|--------|-------|-----------------|--------------------------|--------------------------|---------------|-------|
| 1 | _pendiente_ | | | | | Despliegue inicial |
| 2 | _pendiente_ | | | | | Pruebas y video |
| 3 | _pendiente_ | | | | | Ajustes finales |

**Total consumido:** _pendiente_

---

## Estimación de costo mensual (AWS Pricing Calculator)

Arquitectura encendida 24/7 en us-east-1 con nodos `t3.small`:

| Componente | Tipo | Costo estimado/mes |
|---|---|---|
| Amazon EKS (control plane) | — | ~$73 |
| EC2 nodos (2× t3.small) | t3.small | ~$30 |
| Amazon RDS PostgreSQL | db.t4g.micro, 20 GB gp3, Single-AZ | ~$15 |
| NAT Gateway | 1× us-east-1 | ~$33 |
| ALB (Load Balancer) | — | ~$18 |
| S3 (frontend + estado Terraform) | — | ~$1 |
| CloudFront | — | ~$1 |
| Secrets Manager | 3 secretos | ~$1 |
| CloudWatch + SNS | 2 alarmas | ~$1 |
| **Total estimado** | | **~$173/mes** |

> Referencia: [AWS Pricing Calculator](https://calculator.aws)  
> Con sesiones de 4 horas: ~1–1.5 USD por sesión (nodos t3.small).  
> Con todo encendido un día completo: ~5.5 USD/día.

---

## Control de costos aplicado

- Nodos: 2× `t3.small` (capa gratuita elegible).
- RDS: `db.t4g.micro`, 20 GB `gp3`, Single-AZ.
- 1 solo NAT Gateway para todo el clúster.
- Infraestructura destruida con `terraform destroy` después de cada sesión.
- AWS Budget configurado con alerta a 10 USD.
- Todos los recursos etiquetados con `Proyecto=AP10` y `Alumno=Quispe-Alexandra`.
