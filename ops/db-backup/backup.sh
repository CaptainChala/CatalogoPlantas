#!/bin/sh
# Respalda la base en gs://$BACKUP_BUCKET/db/plantas-<fecha>.dump.
# Usa las mismas variables que la API (POSTGRES_*, y PGSSLMODE/PGSSLROOTCERT para el SSL),
# así que el job y el servicio no pueden quedar apuntando a bases distintas.
#
# Restaurar (por el pooler de sesión, puerto 5432):
#   pg_restore --no-owner --no-acl --clean --if-exists -d "<url>" plantas-<fecha>.dump
set -eu

: "${POSTGRES_DB:?falta}" "${POSTGRES_HOST:?falta}" "${BACKUP_BUCKET:?falta}"
export PGDATABASE="$POSTGRES_DB" PGHOST="$POSTGRES_HOST" PGPORT="${POSTGRES_PORT:-5432}"
export PGUSER="${POSTGRES_USER:-postgres}" PGPASSWORD="${POSTGRES_PASSWORD:-}"

STAMP=$(date -u +%Y-%m-%dT%H%M%SZ)
FILE="/tmp/plantas-${STAMP}.dump"

# Solo el schema public: los demás son internos de Supabase.
pg_dump --format=custom --no-owner --no-acl --schema=public --file="$FILE"
echo "dump ok: $(du -h "$FILE" | cut -f1)"

# Cloud Run entrega el token de la cuenta de servicio del job en el servidor de metadata.
TOKEN=$(curl -sf -H "Metadata-Flavor: Google" \
  "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token" \
  | sed -E 's/.*"access_token":"([^"]+)".*/\1/')

curl -sf -X POST \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/octet-stream" \
  --data-binary @"$FILE" \
  "https://storage.googleapis.com/upload/storage/v1/b/${BACKUP_BUCKET}/o?uploadType=media&name=db/plantas-${STAMP}.dump" \
  > /dev/null

echo "subido: gs://${BACKUP_BUCKET}/db/plantas-${STAMP}.dump"
