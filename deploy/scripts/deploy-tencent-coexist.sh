#!/usr/bin/env bash
# Deploy NovaPanda node beside TokenLab + /tianjin (no Docker, no Caddy).
set -euo pipefail

echo "== preserve existing apps =="
curl -fsS -o /dev/null -w "tokenlab %{http_code}\n" https://suantokenai.online/
curl -fsS -o /dev/null -w "tianjin %{http_code}\n" https://suantokenai.online/tianjin/

sudo mkdir -p /opt/novapanda/data
sudo rm -f /opt/novapanda/src/.git/shallow.lock || true
if [ ! -d /opt/novapanda/src/.git ]; then
  sudo rm -rf /opt/novapanda/src
  sudo git clone --depth 1 https://github.com/novapanda-protocol/novapanda.git /opt/novapanda/src
else
  sudo git -C /opt/novapanda/src fetch --depth 1 origin main || true
  sudo git -C /opt/novapanda/src reset --hard origin/main || true
fi
sudo chown -R ubuntu:ubuntu /opt/novapanda

echo "== venv + install =="
python3 -m venv /opt/novapanda/venv
/opt/novapanda/venv/bin/pip install -q -U pip setuptools wheel
/opt/novapanda/venv/bin/pip install -q -e /opt/novapanda/src

TOKEN="$(openssl rand -hex 32)"
mkdir -p /opt/novapanda/src/deploy/env
cat > /opt/novapanda/src/deploy/env/production.env <<EOF
NODE_DOMAIN=novapanda.suantokenai.online
NOVAPANDA_AUTH=1
NOVAPANDA_SETTLEMENT=mock
NOVAPANDA_DB=/opt/novapanda/data/novapanda.sqlite
NOVAPANDA_ADMIN_TOKEN=${TOKEN}
NOVAPANDA_WITNESS_V2=0
NOVAPANDA_FEDERATION_V2=0
EOF
chmod 600 /opt/novapanda/src/deploy/env/production.env

echo "== systemd =="
sudo tee /etc/systemd/system/novapanda-node.service >/dev/null <<'UNIT'
[Unit]
Description=NovaPanda reference node (mock)
After=network.target

[Service]
Type=simple
User=ubuntu
Group=ubuntu
WorkingDirectory=/opt/novapanda/src
EnvironmentFile=/opt/novapanda/src/deploy/env/production.env
ExecStart=/opt/novapanda/venv/bin/uvicorn novapanda.node.app:create_app_from_config --factory --host 127.0.0.1 --port 8000
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable --now novapanda-node.service
sleep 4
curl -fsS http://127.0.0.1:8000/health
echo
sudo systemctl --no-pager -l status novapanda-node.service | head -20

echo "== nginx vhost (do not touch suantokenai sites) =="
sudo tee /etc/nginx/sites-available/novapanda-node >/dev/null <<'NGX'
server {
  listen 80;
  listen [::]:80;
  server_name novapanda.suantokenai.online www.novapanda.suantokenai.online;

  location / {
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

echo "== certbot =="
if command -v certbot >/dev/null; then
  sudo certbot --nginx -d novapanda.suantokenai.online --non-interactive --agree-tos --register-unsafely-without-email --redirect || \
  sudo certbot --nginx -d novapanda.suantokenai.online -d www.novapanda.suantokenai.online --non-interactive --agree-tos --register-unsafely-without-email --redirect || true
fi

echo "== final checks =="
curl -fsS -o /dev/null -w "tokenlab %{http_code}\n" https://suantokenai.online/
curl -fsS -o /dev/null -w "tianjin %{http_code}\n" https://suantokenai.online/tianjin/
curl -fsS -o /dev/null -w "np_http %{http_code}\n" http://novapanda.suantokenai.online/health || true
curl -fsS -o /dev/null -w "np_https %{http_code}\n" https://novapanda.suantokenai.online/health || true
curl -fsS http://127.0.0.1:8000/health; echo
curl -fsS http://127.0.0.1:8000/.well-known/novapanda.json | head -c 180; echo
echo "DONE"
