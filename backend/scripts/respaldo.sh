#!/usr/bin/env bash
# Respalda la base de datos y las fotos en ~/respaldos/prod-AAAA-MM-DD.tar.gz y deja solo los 4 más nuevos.
# Uso: bash backend/scripts/respaldo.sh
set -euo pipefail

cd "$(dirname "$0")/.."
destino="$HOME/respaldos"
archivo="$destino/prod-$(date +%F).tar.gz"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$destino" media

# Copia consistente aunque la app esté escribiendo (un cp podría tomar el archivo a medias).
python3 -c 'import sqlite3, sys; sqlite3.connect(sys.argv[1]).backup(sqlite3.connect(sys.argv[2]))' db.sqlite3 "$tmp/db.sqlite3"
tar czf "$archivo" -C "$tmp" db.sqlite3 -C "$PWD" media

ls -1t "$destino"/prod-*.tar.gz | tail -n +5 | xargs -r -d '\n' rm --
echo "Respaldo: $archivo ($(du -h "$archivo" | cut -f1))"
