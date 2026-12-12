#!/usr/bin/env bash
# Nightly backup of the database (everything: content, users, CMS settings) and of the uploaded files.
#   ./backup.sh                 uses docker-compose.prod.yml in this folder
#   COMPOSE="docker compose -f ../backend/docker-compose.yml" ./backup.sh     (the development stack)
# Dumps go to ./backups, the newest BACKUP_KEEP_DAYS days are kept. With BACKUP_S3_BUCKET set they are copied to that Space too.
# Install on the Droplet:  crontab -e   ->   15 2 * * * /opt/universta/deploy/backup.sh >> /var/log/universta-backup.log 2>&1
set -euo pipefail
cd "$(dirname "$0")"
[ -f .env ] && set -a && . ./.env && set +a
COMPOSE="${COMPOSE:-docker compose -f docker-compose.prod.yml}"
KEEP="${BACKUP_KEEP_DAYS:-14}"
STAMP="$(date +%Y-%m-%d_%H%M)"
mkdir -p backups

DUMP="backups/abroad_${STAMP}.dump"
# custom format: compressed, and pg_restore can restore single tables
$COMPOSE exec -T db pg_dump -U abroad -d abroad -Fc > "${DUMP}.partial"
[ -s "${DUMP}.partial" ] || { echo "backup failed: empty dump"; rm -f "${DUMP}.partial"; exit 1; }
mv "${DUMP}.partial" "$DUMP"
echo "database: $DUMP ($(du -h "$DUMP" | cut -f1))"

# uploaded files (only when they live on this server)
if [ "${STORAGE_LOCATIONS:-local}" = "local" ] && docker volume inspect universta_uploads >/dev/null 2>&1; then
  docker run --rm -v universta_uploads:/data:ro -v "$PWD/backups:/out" alpine tar czf "/out/uploads_${STAMP}.tar.gz" -C /data . && echo "uploads:  backups/uploads_${STAMP}.tar.gz"
fi

if [ -n "${BACKUP_S3_BUCKET:-}" ]; then
  for f in "$DUMP" "backups/uploads_${STAMP}.tar.gz"; do
    [ -f "$f" ] && aws s3 cp "$f" "s3://${BACKUP_S3_BUCKET}/$(basename "$f")" --endpoint-url "${SPACES_ENDPOINT:?SPACES_ENDPOINT is needed for BACKUP_S3_BUCKET}" --only-show-errors
  done
  echo "copied to s3://${BACKUP_S3_BUCKET}"
fi

find backups -type f \( -name 'abroad_*.dump' -o -name 'uploads_*.tar.gz' \) -mtime "+${KEEP}" -delete
echo "done $(date -Is)"
