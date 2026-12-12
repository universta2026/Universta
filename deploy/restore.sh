#!/usr/bin/env bash
# Restores a dump made by backup.sh (or `pg_dump -Fc` of your development database) into the RUNNING database container.
# It REPLACES everything in the database. Stop the website and the CMS first so nothing writes during the restore:
#   docker compose -f docker-compose.prod.yml stop web directus api
#   ./restore.sh backups/abroad_2026-12-11_0215.dump
#   docker compose -f docker-compose.prod.yml up -d
set -euo pipefail
cd "$(dirname "$0")"
DUMP="${1:?usage: ./restore.sh <dump file>}"
COMPOSE="${COMPOSE:-docker compose -f docker-compose.prod.yml}"
[ -s "$DUMP" ] || { echo "no such dump: $DUMP"; exit 1; }
read -r -p "This REPLACES the whole database with $DUMP. Type YES to continue: " ok
[ "$ok" = "YES" ] || { echo "cancelled"; exit 1; }
$COMPOSE exec -T db psql -U abroad -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS abroad WITH (FORCE)" -c "CREATE DATABASE abroad OWNER abroad"
$COMPOSE exec -T db pg_restore -U abroad -d abroad --no-owner --role=abroad --exit-on-error < "$DUMP"
echo "restored. Start everything again (docker compose up -d); the 'migrate' step brings the tables up to the current version."
