#!/usr/bin/env bash
# One-time bootstrap: obtains the first Let's Encrypt certificate for DOMAIN.
# Run this ONCE, before the first `docker compose --env-file .env.prod
# -f docker-compose.prod.yml up -d`. Solves the chicken-and-egg problem where
# nginx's HTTPS server block needs a cert file to even start, but Certbot
# needs nginx running (to serve the HTTP-01 challenge) to obtain one: this
# script creates a throwaway self-signed cert first so nginx can boot, then
# swaps in the real one and reloads.
#
# Adapted from the well-known community nginx+certbot bootstrap pattern
# (https://github.com/wmnnd/nginx-certbot).

set -euo pipefail
cd "$(dirname "$0")/.."

ENV_FILE=".env.prod"
COMPOSE_FILE="docker-compose.prod.yml"
COMPOSE="docker compose --env-file $ENV_FILE -f $COMPOSE_FILE"

if [ ! -f "$ENV_FILE" ]; then
  echo "$ENV_FILE not found. Copy .env.prod.example to $ENV_FILE and fill in DOMAIN/CERTBOT_EMAIL first." >&2
  exit 1
fi

# shellcheck disable=SC1090
set -a; source "$ENV_FILE"; set +a

if [ -z "${DOMAIN:-}" ] || [ -z "${CERTBOT_EMAIL:-}" ]; then
  echo "DOMAIN and CERTBOT_EMAIL must both be set in $ENV_FILE" >&2
  exit 1
fi

echo "### Building images ###"
$COMPOSE build

echo "### Creating a dummy self-signed certificate for $DOMAIN so nginx can start ###"
$COMPOSE run --rm --entrypoint "\
  mkdir -p /etc/letsencrypt/live/$DOMAIN && \
  openssl req -x509 -nodes -newkey rsa:2048 -days 1 \
    -keyout /etc/letsencrypt/live/$DOMAIN/privkey.pem \
    -out /etc/letsencrypt/live/$DOMAIN/fullchain.pem \
    -subj /CN=localhost" certbot

echo "### Starting nginx (frontend) and backend ###"
$COMPOSE up -d mysql backend frontend

echo "### Deleting the dummy certificate ###"
$COMPOSE run --rm --entrypoint "\
  rm -rf /etc/letsencrypt/live/$DOMAIN /etc/letsencrypt/archive/$DOMAIN /etc/letsencrypt/renewal/$DOMAIN.conf" certbot

echo "### Requesting the real Let's Encrypt certificate for $DOMAIN ###"
$COMPOSE run --rm --entrypoint "\
  certbot certonly --webroot -w /var/www/certbot \
    -d $DOMAIN \
    --email $CERTBOT_EMAIL \
    --rsa-key-size 2048 \
    --agree-tos \
    --no-eff-email \
    --force-renewal" certbot

echo "### Reloading nginx with the real certificate ###"
$COMPOSE exec frontend nginx -s reload

echo "### Starting the certbot auto-renewal loop ###"
$COMPOSE up -d certbot

echo "Done. https://$DOMAIN should now be serving over HTTPS."
