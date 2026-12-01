# ADR-03 · Estrategia de CI/CD

**Fecha:** 2026-11-28  
**Estado:** Aceptado

---

## Contexto

El pipeline debe construir la imagen Docker, subirla a ECR y actualizar el Deployment en EKS en cada push a `main`, sin usar llaves de acceso AWS de larga duración almacenadas en GitHub.

## Opciones evaluadas

| Opción | Descripción | Ventaja | Desventaja |
|--------|-------------|---------|------------|
| A | GitHub Actions con OIDC (sin llaves) | Sin secretos de larga duración; credenciales temporales por ejecución | Requiere configurar un Identity Provider en IAM |
| B | GitHub Actions con `AWS_ACCESS_KEY_ID` en Secrets | Más simple de configurar | Llaves de larga duración; penalidad de −4 puntos si se suben al repo |
| C | GitOps con Argo CD | Despliegue declarativo; rollback sencillo | Mayor complejidad de configuración para el alcance de la práctica |

## Decisión

**Opción A**: GitHub Actions con OIDC.

- Se crea un IAM Identity Provider para `token.actions.githubusercontent.com`.
- El rol IAM `github-actions-role` tiene permisos mínimos: `ecr:*` sobre los repositorios de EthiAudit y `eks:DescribeCluster` para obtener el kubeconfig.
- En cada push a `main` el workflow: construye la imagen, la etiqueta con `v<run_number>`, la sube a ECR y ejecuta `kubectl set image` para actualizar el Deployment.

## Consecuencias

- Ninguna llave de acceso se almacena en GitHub Secrets ni en el repositorio.
- El token OIDC caduca en minutos; si el pipeline falla a mitad no queda credencial activa.
- El workflow se puede extender fácilmente a los 3 servicios replicando el mismo job con una matriz (`strategy.matrix`).

## Costo

Sin costo adicional. GitHub Actions tiene 2 000 minutos/mes gratuitos; cada ejecución del pipeline tarda aproximadamente 3–5 minutos.
