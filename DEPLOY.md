# Deploying to Ubuntu (vtt.theinfiniti.ai)

This deploys the full stack (MySQL + backend + frontend) via Docker Compose,
with nginx terminating HTTPS using a free Let's Encrypt certificate.

**Before you start**: point a DNS A record for `vtt.theinfiniti.ai` at this
server's public IP, and make sure ports 80 and 443 are open (cloud provider
security group / firewall) — Let's Encrypt's HTTP-01 challenge needs port 80
reachable from the internet to issue the certificate.

## 1. Install Docker on Ubuntu

```bash
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER
newgrp docker   # or log out/in
```

Verify: `docker compose version` should print a Compose v2 version.

## 2. Clone the repo

```bash
git clone https://github.com/krishnakp20/ai_research.git ai-medical-scribe
cd ai-medical-scribe
```

## 3. Configure the backend

```bash
cp backend/.env.example backend/.env
nano backend/.env
```

Fill in real values for `SECRET_KEY` (generate with
`python3 -c "import secrets; print(secrets.token_urlsafe(64))"`),
`DEEPGRAM_API_KEY`, and `OPENAI_API_KEY`. You can leave `DATABASE_URL`,
`SCRIBE_CORS_ORIGINS`, `ENV`, and `DEBUG` as-is — `docker-compose.prod.yml`
overrides those four for you (pointing at the `mysql` container and the real
domain).

## 4. Configure deployment secrets

```bash
cp .env.prod.example .env.prod
nano .env.prod
```

Set `DOMAIN=vtt.theinfiniti.ai`, your `CERTBOT_EMAIL`, and generate strong
values for `MYSQL_PASSWORD` / `MYSQL_ROOT_PASSWORD`
(`openssl rand -hex 24` for each).

## 5. Bootstrap the HTTPS certificate (one-time only)

```bash
chmod +x deploy/init-letsencrypt.sh
./deploy/init-letsencrypt.sh
```

This builds the images, boots nginx with a throwaway self-signed cert so it
can start at all, obtains the real Let's Encrypt certificate over port 80,
then reloads nginx with it. It also starts the `mysql` and `backend`
containers along the way. See the script's comments for why the throwaway
cert step exists.

## 6. Run the database migration

```bash
docker compose --env-file .env.prod -f docker-compose.prod.yml exec backend alembic upgrade head
```

## 7. Verify

```bash
curl -I https://vtt.theinfiniti.ai
docker compose --env-file .env.prod -f docker-compose.prod.yml ps
docker compose --env-file .env.prod -f docker-compose.prod.yml logs -f backend
```

Open `https://vtt.theinfiniti.ai` in a browser and confirm the app loads over
HTTPS with no certificate warning.

## Redeploying after code changes

```bash
git pull
docker compose --env-file .env.prod -f docker-compose.prod.yml build
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d
# if the DB schema changed:
docker compose --env-file .env.prod -f docker-compose.prod.yml exec backend alembic upgrade head
```

## Certificate renewal

Handled automatically — the `certbot` service in `docker-compose.prod.yml`
runs `certbot renew` on a 12-hour loop and will renew before the 90-day
expiry. No manual action needed once step 5 has run once.

## Known gaps / please verify

I don't have SSH access to this server, so none of the above has been run
end-to-end against a real Ubuntu host or real MySQL instance — everything up
to this point was verified locally against SQLite (MySQL-specific behavior
like JSON columns and enum storage was verified to be dialect-correct, but
never actually run against a live MySQL server). If something fails on first
deploy, the most useful things to share back are:
`docker compose --env-file .env.prod -f docker-compose.prod.yml logs backend`
and `... logs frontend`.
