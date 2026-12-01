-- Esquemas y usuarios para cada microservicio
-- Este script solo se usa en local (Docker Compose).
-- En AWS, los esquemas los crea cada microservicio en su arranque (SQLAlchemy create_all).

CREATE SCHEMA IF NOT EXISTS auditorias;
CREATE SCHEMA IF NOT EXISTS vulnerabilidades;
CREATE SCHEMA IF NOT EXISTS remediaciones;

-- Usuarios locales (en AWS las credenciales vienen de Secrets Manager)
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'svc_auditorias') THEN
    CREATE USER svc_auditorias WITH PASSWORD 'localpassword';
  END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'svc_vulnerabilidades') THEN
    CREATE USER svc_vulnerabilidades WITH PASSWORD 'localpassword';
  END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'svc_remediacion') THEN
    CREATE USER svc_remediacion WITH PASSWORD 'localpassword';
  END IF;
END
$$;

GRANT ALL ON SCHEMA auditorias TO svc_auditorias;
GRANT ALL ON SCHEMA vulnerabilidades TO svc_vulnerabilidades;
GRANT ALL ON SCHEMA remediaciones TO svc_remediacion;
