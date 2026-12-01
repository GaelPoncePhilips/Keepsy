#!/usr/bin/env bash
# Entorno de pruebas (keepsy.gaelcloud.org/test): reemplaza la base instragram_test por una copia de la de producción.
# Lo llama el botón "Pull" de Ajustes (POST /api/dev/pull) y remote.sh la primera vez. Borra TODO lo que hubiera en la de pruebas.
set -euo pipefail
PG() { docker exec -i instragram-postgres "$@"; }
PG psql -U admin -d postgres -v ON_ERROR_STOP=1 -qAt -c "DROP DATABASE IF EXISTS instragram_test WITH (FORCE)" </dev/null
PG psql -U admin -d postgres -v ON_ERROR_STOP=1 -qAt -c "CREATE DATABASE instragram_test OWNER app" </dev/null
{ echo "SET ROLE app;"; PG pg_dump -U admin --no-owner --no-acl instragram; } | PG psql -U admin -d instragram_test -v ON_ERROR_STOP=1 -q >/dev/null
echo ok
