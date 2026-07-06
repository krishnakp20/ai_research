# syntax=docker/dockerfile:1

# ---- dev: vite dev server with HMR, code bind-mounted by docker-compose ----
FROM node:20-alpine AS dev
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# ---- build: compiles static assets ----
FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# ---- prod: nginx serving the built static files, HTTPS via Let's Encrypt ----
# nginx.prod.conf.template is env-substituted (DOMAIN) automatically by the
# base image's docker-entrypoint before nginx starts — see
# docker-compose.prod.yml and deploy/init-letsencrypt.sh for the cert bootstrap.
FROM nginx:1.27-alpine AS prod
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.prod.conf.template /etc/nginx/templates/default.conf.template
EXPOSE 80 443

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -qO- http://127.0.0.1:80 || exit 1

CMD ["nginx", "-g", "daemon off;"]
