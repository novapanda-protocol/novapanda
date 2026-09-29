#!/usr/bin/env bash
set -euo pipefail

# Preserve existing site root if present
SITE_ROOT=/var/www/novapanda-site

sudo systemctl stop novapanda-node.service || true

# Restore full tree into /opt/novapanda/src (keep data/venv)
sudo mkdir -p /opt/novapanda/src
sudo rm -rf /tmp/np-src-extract
mkdir -p /tmp/np-src-extract
cd /tmp/np-src-extract
unzip -qo /tmp/np-src.zip
test -f pyproject.toml
test -f novapanda/node/app.py

# Overwrite src with restored tree (preserve nothing broken)
sudo rsync -a --delete \
  --exclude '.git' \
  ./ /opt/novapanda/src/

# Recreate production.env (mock); keep SQLITE path
TOKEN=$(openssl rand -hex 32)
sudo mkdir -p /opt/novapanda/src/deploy/env /opt/novapanda/data
sudo tee /opt/novapanda/src/deploy/env/production.env >/dev/null <<E2
NODE_DOMAIN=novapanda.suantokenai.online
NOVAPANDA_AUTH=1
NOVAPANDA_SETTLEMENT=mock
NOVAPANDA_DB=/opt/novapanda/data/novapanda.sqlite
NOVAPANDA_ADMIN_TOKEN=${TOKEN}
NOVAPANDA_WITNESS_V2=0
NOVAPANDA_FEDERATION_V2=0
E2
sudo chmod 600 /opt/novapanda/src/deploy/env/production.env
sudo chown -R ubuntu:ubuntu /opt/novapanda/src /opt/novapanda/data

/opt/novapanda/venv/bin/pip install -q -e /opt/novapanda/src

# Refresh static site from docs
sudo mkdir -p "$SITE_ROOT"
sudo rsync -a --delete \
  --exclude 'CNAME' \
  --exclude '*.md' \
  --exclude 'CHANGELOG*' \
  /opt/novapanda/src/docs/ "$SITE_ROOT/"
sudo chown -R www-data:www-data "$SITE_ROOT" || true

# Ensure nginx site-first config
sudo tee /etc/nginx/sites-available/novapanda-node >/dev/null <<'NGX'
server {
  listen 80;
  listen [::]:80;
  server_name novapanda.suantokenai.online www.novapanda.suantokenai.online;
  return 301 https://$host$request_uri;
}

server {
  listen 443 ssl;
  listen [::]:443 ssl;
  server_name novapanda.suantokenai.online www.novapanda.suantokenai.online;

  ssl_certificate /etc/letsencrypt/live/novapanda.suantokenai.online/fullchain.pem;
  ssl_certificate_key /etc/letsencrypt/live/novapanda.suantokenai.online/privkey.pem;
  include /etc/letsencrypt/options-ssl-nginx.conf;
  ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

  root /var/www/novapanda-site;
  index index.html;

  location / {
    try_files $uri $uri/ $uri.html @node;
  }

  location @node {
    proxy_pass http://127.0.0.1:8000;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
}
NGX
sudo ln -sf /etc/nginx/sites-available/novapanda-node /etc/nginx/sites-enabled/novapanda-node
sudo nginx -t
sudo systemctl reload nginx
sudo systemctl daemon-reload
sudo systemctl restart novapanda-node.service
sleep 3
sudo systemctl is-active novapanda-node.service
curl -fsS http://127.0.0.1:8000/health; echo
curl -fsS -o /dev/null -w "site %{http_code}\n" https://novapanda.suantokenai.online/
curl -fsS https://novapanda.suantokenai.online/ | grep -o '<title>[^<]*</title>'
curl -fsS -o /dev/null -w "play %{http_code}\n" https://novapanda.suantokenai.online/playground
curl -fsS https://novapanda.suantokenai.online/playground | grep -oE 'href="[^"]+">官网' | head -3
curl -fsS -o /dev/null -w "health %{http_code}\n" https://novapanda.suantokenai.online/health
curl -fsS -o /dev/null -w "tokenlab %{http_code}\n" https://suantokenai.online/
curl -fsS -o /dev/null -w "tianjin %{http_code}\n" https://suantokenai.online/tianjin/
echo RESTORE_DONE
