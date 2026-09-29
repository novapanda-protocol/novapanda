#!/usr/bin/env bash
# Serve marketing site at novapanda.suantokenai.online/ ; playground at /playground.
set -euo pipefail

SITE_ROOT=/var/www/novapanda-site
SRC_DOCS=/opt/novapanda/src/docs
NGX=/etc/nginx/sites-available/novapanda-node

sudo mkdir -p "$SITE_ROOT"
sudo rsync -a --delete \
  --exclude '.git' \
  --exclude 'CNAME' \
  --exclude '*.md' \
  --exclude 'CHANGELOG*' \
  "$SRC_DOCS/" "$SITE_ROOT/"
sudo chown -R www-data:www-data "$SITE_ROOT" || sudo chown -R ubuntu:ubuntu "$SITE_ROOT"

# Preserve certbot-managed SSL server block structure; rewrite locations only.
sudo tee "$NGX" >/dev/null <<'NGX'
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

  # Marketing site at / ; API + console fall through when no static file.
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

sudo ln -sf "$NGX" /etc/nginx/sites-enabled/novapanda-node
sudo nginx -t
sudo systemctl reload nginx
sudo systemctl restart novapanda-node.service
sleep 2

echo "== checks =="
curl -fsS -o /dev/null -w "site %{http_code}\n" https://novapanda.suantokenai.online/
curl -fsS https://novapanda.suantokenai.online/ | head -c 180; echo
curl -fsS -o /dev/null -w "play %{http_code}\n" https://novapanda.suantokenai.online/playground
curl -fsS https://novapanda.suantokenai.online/playground | grep -oE 'href="[^"]*"(>官网|[^>]*>试用台)' | head -10 || true
curl -fsS -o /dev/null -w "health %{http_code}\n" https://novapanda.suantokenai.online/health
curl -fsS -o /dev/null -w "tokenlab %{http_code}\n" https://suantokenai.online/
curl -fsS -o /dev/null -w "tianjin %{http_code}\n" https://suantokenai.online/tianjin/
echo DONE
