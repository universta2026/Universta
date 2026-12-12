#!/usr/bin/env bash
# Creates deploy/.env from .env.example with fresh random secrets. Safe to run once; it refuses to overwrite an existing .env.
#   ./init_env.sh example.com you@example.com
set -euo pipefail
cd "$(dirname "$0")"
[ -e .env ] && { echo ".env exists already: delete it first if you really want new secrets (that logs everybody out and changes the database password)."; exit 1; }
DOMAIN="${1:?usage: ./init_env.sh <domain> <email for certificate notices>}"
EMAIL="${2:?usage: ./init_env.sh <domain> <email for certificate notices>}"
secret() { openssl rand -hex "${1:-32}"; }
cp .env.example .env
sed -i \
  -e "s|^DOMAIN=.*|DOMAIN=${DOMAIN}|" \
  -e "s|^ACME_EMAIL=.*|ACME_EMAIL=${EMAIL}|" \
  -e "s|^POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=$(secret 24)|" \
  -e "s|^DIRECTUS_KEY=.*|DIRECTUS_KEY=$(secret 24)|" \
  -e "s|^DIRECTUS_SECRET=.*|DIRECTUS_SECRET=$(secret 32)|" \
  -e "s|^PREVIEW_TOKEN=.*|PREVIEW_TOKEN=$(secret 32)|" \
  -e "s|^REVALIDATE_SECRET=.*|REVALIDATE_SECRET=$(secret 32)|" \
  -e "s|^EMAIL_FROM=.*|EMAIL_FROM=no-reply@${DOMAIN}|" \
  .env
chmod 600 .env
echo "deploy/.env created with new secrets (readable by you only)."
echo "Still to fill in by hand: DIRECTUS_ADMIN_EMAIL / DIRECTUS_ADMIN_PASSWORD, the SMTP_* values, and the SPACES_* values if you use a Space."
