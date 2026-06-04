# Deployment guide

Two paths: bare Gunicorn behind a reverse proxy, or Docker.

## 1. Gunicorn + reverse proxy

```bash
pip install gunicorn

export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export FLASK_ENV=production
export FLASK_DEBUG=0
export DATABASE_URL="mysql+pymysql://app:strong-pw@db-host/css_system"
export ADMIN_USERNAME=admin
export ADMIN_PASSWORD="$(openssl rand -hex 16)"

gunicorn -w 4 -k gthread -b 0.0.0.0:8000 'css_system.web.app:create_app()'
```

Put Nginx / Caddy / a managed load balancer in front of it to terminate TLS,
gzip, and serve `static/` directly.

### Nginx snippet

```nginx
server {
    server_name css.example.com;
    listen 443 ssl http2;

    location /static/ {
        alias /opt/css-system/src/css_system/web/static/;
        expires 7d;
        access_log off;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

## 2. Docker

```bash
docker build -t css-system .
docker run -d --name css \
  -p 8000:8000 \
  -e SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')" \
  -e FLASK_ENV=production \
  -e DATABASE_URL="sqlite:////data/css.sqlite3" \
  -e ADMIN_PASSWORD="$(openssl rand -hex 16)" \
  -v css-data:/data \
  css-system
```

Or for app + MySQL together:

```bash
docker compose up -d
```

## Production checklist

- [ ] `SECRET_KEY` is at least 32 random bytes and is **not** the example value.
- [ ] `FLASK_ENV=production`, `FLASK_DEBUG=0`.
- [ ] `ADMIN_PASSWORD` changed from the default.
- [ ] HTTPS in front (TLS termination at the proxy).
- [ ] Database backups configured (especially if using MySQL).
- [ ] `DATABASE_URL` user has the minimum privileges it needs
      (SELECT/INSERT/UPDATE on the four tables; no DDL after the initial schema).
- [ ] Reverse proxy enforces a reasonable request-body size limit (e.g. 1 MB).
- [ ] If exposing `/admin/`, also consider IP-allowlisting at the proxy.

## Production-grade Tailwind (optional)

Currently `base.html` loads Tailwind from the CDN — quick to develop with, but
ships unpurged CSS. For production, switch to the standalone Tailwind binary
to emit a purged stylesheet:

```bash
# https://github.com/tailwindlabs/tailwindcss/releases — pick your platform
./tailwindcss \
  -i src/css_system/web/static/css/app.css \
  -o src/css_system/web/static/css/app.build.css \
  --content "src/css_system/web/templates/**/*.html" \
  --minify
```

Then swap the CDN `<script>` in `base.html` for a `<link>` to
`url_for('static', filename='css/app.build.css')`. CI can run this in a build
step.
