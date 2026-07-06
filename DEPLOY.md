# Deploying to Ubuntu (vtt.theinfiniti.ai)

This server already runs other apps behind a system-installed **Apache**
(bound to ports 80/443), plus other Docker containers (e.g. `livekit-sip`).
This app's containers do **not** touch ports 80/443 — they bind to
loopback-only internal ports, and the existing Apache reverse-proxies
`vtt.theinfiniti.ai` to them, terminating TLS itself (same as it does for
every other domain on this box).

**Before you start**: point a DNS A record for `vtt.theinfiniti.ai` at this
server's public IP (needed for Certbot to issue a certificate).

## 1. Clone the repo

```bash
git clone https://github.com/krishnakp20/ai_research.git ai-medical-scribe
cd ai-medical-scribe
```

## 2. Configure the backend

```bash
cp backend/.env.example backend/.env
nano backend/.env
```

Fill in real values for `SECRET_KEY` (generate with
`python3 -c "import secrets; print(secrets.token_urlsafe(64))"`),
`DEEPGRAM_API_KEY`, and `OPENAI_API_KEY`. Leave `DATABASE_URL`,
`SCRIBE_CORS_ORIGINS`, `ENV`, `DEBUG` as-is — `docker-compose.prod.yml`
overrides those four for you.

## 3. Configure deployment secrets

```bash
cp .env.prod.example .env.prod
nano .env.prod
```

Set `DOMAIN=vtt.theinfiniti.ai` and generate strong values for
`MYSQL_PASSWORD` / `MYSQL_ROOT_PASSWORD` (`openssl rand -hex 24` each).

## 4. Pick free internal ports

`docker-compose.prod.yml` binds the frontend to `127.0.0.1:8090` and the
backend to `127.0.0.1:8091`. Confirm these aren't already in use by anything
else on this box:

```bash
sudo ss -tlnp | grep -E ':8090|:8091'
```

(Existing services here already use 8020/8030/8060/8070, so 8090/8091 should
be free — but double-check. If not, change both the `docker-compose.prod.yml`
port mappings and the Apache vhost's `ProxyPass` targets to match.)

## 5. Build and start the app containers

```bash
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d --build
docker compose --env-file .env.prod -f docker-compose.prod.yml exec backend alembic upgrade head
```

Sanity check before touching Apache:

```bash
curl -I http://127.0.0.1:8090
curl -I http://127.0.0.1:8091/health
```

Both should return `200 OK` (or `HTTP/1.1 200` for the second). If not, check
`docker compose --env-file .env.prod -f docker-compose.prod.yml logs`.

## 6. Add the Apache vhost

```bash
sudo a2enmod proxy proxy_http proxy_wstunnel headers
sudo cp deploy/apache-vtt.theinfiniti.ai.conf /etc/apache2/sites-available/
sudo a2ensite vtt.theinfiniti.ai.conf
sudo apache2ctl configtest
sudo systemctl reload apache2
```

At this point `http://vtt.theinfiniti.ai` should load the app (over plain
HTTP — the next step adds TLS).

## 7. Get an HTTPS certificate

```bash
sudo apt install -y certbot python3-certbot-apache   # if not already installed
sudo certbot --apache -d vtt.theinfiniti.ai --redirect
```

`--redirect` makes Certbot auto-configure the HTTP→HTTPS redirect and create
the port-443 vhost for you. Follow its prompts (email, ToS).

## 8. Verify

```bash
curl -I https://vtt.theinfiniti.ai
```

Open `https://vtt.theinfiniti.ai` in a browser and confirm the app loads with
a valid certificate (no warnings).

## Redeploying after code changes

```bash
git pull
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d --build
# if the DB schema changed:
docker compose --env-file .env.prod -f docker-compose.prod.yml exec backend alembic upgrade head
```

Apache's config doesn't need to change for app updates — only if you ever
change the internal port numbers.

## Certificate renewal

Certbot installs its own systemd timer (`certbot.timer`) that renews
automatically before the 90-day expiry — this is standard for
`python3-certbot-apache` and needs no extra setup from this project.

## Known gaps / please verify

I don't have SSH access to this server, so none of the above has been run
end-to-end — everything up to this point was verified locally against
SQLite (MySQL-specific behavior like JSON columns and enum storage was
verified to be dialect-correct, but never actually run against a live MySQL
server), and I have no visibility into this specific Apache installation's
existing config beyond what you pasted from `ss`/`docker ps`. If something
fails, the most useful things to share back are:
`docker compose --env-file .env.prod -f docker-compose.prod.yml logs`,
`sudo apache2ctl configtest`, and `sudo journalctl -u apache2 -n 50`.
