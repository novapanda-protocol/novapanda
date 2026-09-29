#!/usr/bin/env bash
set -euo pipefail
sudo mkdir -p /opt/novapanda/src/docs /opt/novapanda/src/novapanda/node /tmp/np-docs-extract
sudo rm -rf /tmp/np-docs-extract
mkdir -p /tmp/np-docs-extract
cd /tmp/np-docs-extract
unzip -qo /tmp/np-docs.zip
test -f index.html
sudo rsync -a --delete ./ /opt/novapanda/src/docs/
sudo cp /tmp/console_render.py /tmp/console_data.py /tmp/dashboard.py /tmp/app.py /tmp/public_urls.py \
  /opt/novapanda/src/novapanda/node/
grep -n 'href="/">' /opt/novapanda/src/novapanda/node/console_render.py | head -5
grep -n 'playground' /opt/novapanda/src/novapanda/node/app.py | head -5
chmod +x /tmp/site-on-tencent.sh
bash /tmp/site-on-tencent.sh
