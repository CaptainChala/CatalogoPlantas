# Respaldo semanal de la base, corre como el Cloud Run Job `plantas-db-backup`.
# pg_dump tiene que ser de la misma versión mayor que el servidor o más nueva:
# subir este tag si Supabase actualiza el Postgres del proyecto.
FROM postgres:17-alpine

RUN apk add --no-cache curl

COPY backup.sh /usr/local/bin/backup.sh
RUN chmod +x /usr/local/bin/backup.sh

USER postgres
ENTRYPOINT ["/usr/local/bin/backup.sh"]
