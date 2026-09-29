# 腾讯云共存部署 · TokenLab + NovaPanda 零号

> **现象**：AWS `node.novapanda.io` 已下线；腾讯机 `124.220.3.218` 上已有 [TokenLab](https://suantokenai.online/)（nginx → Express）。  
> **标准**：规范主机名仍为 **`node.novapanda.io`**；迁移期用备份入口，**只换入口、不换协议面**。  
> **动作**：nginx 按 `server_name` 分流；Docker **只跑 node、不起 Caddy**（避免抢 80/443）。  
> **落地层**：本文件 · `docker-compose.nginx-coexist.yml` · 官网「更新中」条。

---

## 主机名策略

| 主机名 | 角色 |
|--------|------|
| `suantokenai.online` | TokenLab（**勿动根站**）+ `/tianjin/` |
| `novapanda.suantokenai.online` `/` | **本机静态官网**（`docs/` → `/var/www/novapanda-site`；与 novapanda.io 同内容镜像） |
| `novapanda.suantokenai.online` `/playground` | 零号 Developer Playground |
| `novapanda.suantokenai.online` `/health` 等 | API / Manifest 仍在本机 |
| `node.novapanda.io` | **规范名**（DNS 切到同机后恢复） |

对外一句话：

> Reference node `node.novapanda.io` is being relocated. Temporary endpoint: `https://novapanda.suantokenai.online` — same `/health` and `/.well-known/novapanda.json`. Settlement remains **mock**.

---

## 你侧准备（DNS）

1. A 记录：`novapanda.suantokenai.online` → `124.220.3.218`  
2. （稍后）A 记录：`node.novapanda.io` → `124.220.3.218`（Namecheap 等；先备份站跑通再切）  
3. 安全组：公网 **80/443**；**不要**公网放行 8000

---

## 上机步骤（SSH 后执行）

### 0. 对齐现网（必做）

```bash
sudo nginx -t
sudo ss -lntp | head -40
# 确认 80/443 已被 nginx 占用；记下 TokenLab 站点配置路径
ls /etc/nginx/sites-enabled/
```

### 1. 装节点（不起 Caddy）

```bash
sudo mkdir -p /opt/novapanda
sudo git clone --depth 1 https://github.com/novapanda-protocol/novapanda.git /opt/novapanda/src
# 若尚未 push 含本文件的 commit：可 scp 本机仓库或 git pull 后再部署

cd /opt/novapanda/src
sudo cp deploy/env/mock.env.example deploy/env/production.env
# 编辑 production.env：ADMIN_TOKEN、NODE_DOMAIN=novapanda.suantokenai.online

cd deploy/docker
sudo docker compose -f docker-compose.yml -f docker-compose.nginx-coexist.yml \
  --env-file ../env/production.env up -d --build --scale caddy=0
# 仅 node 监听 127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/health
```

### 2. nginx 增加站点（示例）

写入例如 `/etc/nginx/sites-available/novapanda-node`：

```nginx
server {
    listen 80;
    server_name novapanda.suantokenai.online;
    # 证书就绪后：listen 443 ssl; 并 include snippets/ssl...

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
sudo ln -sf /etc/nginx/sites-available/novapanda-node /etc/nginx/sites-enabled/
sudo certbot --nginx -d novapanda.suantokenai.online   # 若用 certbot
sudo nginx -t && sudo systemctl reload nginx
```

### 3. 验收（两边都要绿）

```bash
curl -fsS https://novapanda.suantokenai.online/health
curl -fsS https://novapanda.suantokenai.online/.well-known/novapanda.json | head -c 200
curl -fsS -o /dev/null -w "%{http_code}\n" https://suantokenai.online/
curl -fsS -o /dev/null -w "%{http_code}\n" https://suantokenai.online/api/v1/calculate
```

### 4. 切回规范名（DNS 已指向本机后）

- nginx 增加 `server_name node.novapanda.io;`（可与备份同 `proxy_pass`）  
- `production.env` 里 `NODE_DOMAIN=node.novapanda.io`  
- 备份站可保留作 mirror  

### 5. 本机巡检

```powershell
.\deploy\scripts\health-watch.ps1 -Url https://novapanda.suantokenai.online/health
# DNS 切回后：
.\deploy\scripts\health-watch.ps1 -Url https://node.novapanda.io/health
```

---

## 禁止

- 对公网暴露 8000  
- `docker compose` 默认起 **Caddy** 抢 80/443  
- 把 NovaPanda 挂到 TokenLab 的 `/` 或未约定路径前缀  

---

## 同域官网（已落地）

- `/` → `/var/www/novapanda-site`（`docs/` 镜像）；`/playground` + 无静态文件路径 → `127.0.0.1:8000`
- 更新静态站：`deploy/scripts/site-on-tencent.sh`
- 全量恢复源码+env+站点：`deploy/scripts/restore-tencent-src.sh`（误删 `/opt/novapanda/src` 时用）
- 控制台「官网」为同域 `/`，勿再写死 `https://novapanda.io/`

---

## 与旧 AWS 脚本

| 旧 | 新 |
|----|-----|
| `install-node.sh`（含 Caddy） | 本文件 + `nginx-coexist` compose |
| `AWS_P2_OPS.md` | 历史参考；新机用本文 |
| `update-node.sh` 默认 curl node.novapanda.io | 迁移期改测备份 URL 或本机 `127.0.0.1:8000` |
