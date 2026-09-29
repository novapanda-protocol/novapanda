# 工作记录 · 2026-09-29

> Embodied 具身适配器竖切 · 设计先行 · 未改 CORE `TRANSITIONS`  
> 分支：`main`

---

## 交付摘要

| 项 | 落点 |
|----|------|
| 设计真源 | `adapters/EMBODIED.md` v0.2（安全否决 · 双侧 Evidence · 时延分层 · 最小遥测 · 健康 CI） |
| Unitree Go2 example | `adapters/unitree_go2/` · `demo/embodied_unitree_mock.py` |
| 配置引擎 | `adapters/generic_engine/`（Mock · Intent Suggestion · `compare_evidence` · 优雅降级） |
| Skeleton 四家 | `agibot_a2` · `geekplus_amr` · `huawei_mdc` · `meituan_delivery` |
| 批测 demo | `demo/embodied_batch_smoke.py`（**19×** deliverable + **1×** mock SETTLED） |
| Top20 目录 | `adapters/top20_catalog.json` · 脚本 `--from-catalog` · 1 example + 19 skeleton |
| 30 笔 SETTLED | `tests/test_embodied_settled_30.py` · `demo/embodied_settled_30.py`（mock · Top20 循环） |
| README | 中英文摘要（具身 Top20 · 腾讯同域入口 · 验收命令） |
| 健康断言 | `tests/test_adapter_health.py`（失败即红，**不写回** manifest） |
| 增量脚本 | `scripts/generate_vendor_skeletons.py` |
| 场景 | `S-embodied-unitree-mock` · `S-embodied-batch-smoke` |
| CI / gatekeeper | 接入 unitree · generic · health · 两个 embodied demo |

---

## 验收（提交前）

```text
pytest tests/test_generic_engine.py tests/test_adapter_health.py \
       tests/test_unitree_go2_adapter.py tests/test_ecosystem_adapters.py
→ 45 passed, 1 skipped (ros2 pointer)
```

---

## 红线（未破）

- 适配器不签发 VDC、不改 `TRANSITIONS`
- 双侧偏差只标注 `variance_*`；争议走既有 `DISPUTED`
- skeleton ≠ OEM「已对接」；`settlement_note=mock`
- 无 rclpy/mqtt 硬依赖（`optional-dependencies.ros2 = []` 仅为标记）

---

## 刻意后置

真 ROS/MQTT 订阅 · Top20×SETTLED · 毫秒级 P2P 通道 · CI 自动改 status

（Top20 **skeleton 占坑**已用配置跑完；仍不做 20 笔结算表演。）

---

## 附录 · 零号迁移（同日后续）

| 项 | 落点 |
|----|------|
| 共存运维 | `deploy/TENCENT_COEXIST.md` · `docker-compose.nginx-coexist.yml` |
| 备份入口 | `novapanda.suantokenai.online`（规范名仍 `node.novapanda.io`） |
| 官网条 | `docs/index.html` · `embodied.html` · EN · README（北极星口号含具身） |
| 巡检默认 | `health-watch.ps1` → 备份 URL |
| Git | `origin/main` 已含 `fb7bfd8`…`04b3fc8`（具身叙事 + 口号 + playground CTA） |

---

## 附录 · 腾讯机同域官网（同日晚）

> **现象**：试用台「官网」仍链到 `https://novapanda.io/`，备份域 `/` 曾 302 到 Pages。  
> **标准**：`novapanda.suantokenai.online` 本机即可读官网；试用台与官网同域分流。  
> **动作**：静态站落盘 + nginx `try_files`；控制台相对路径；补 `/playground` 路由。  
> **落地层**：nginx · `/var/www/novapanda-site` · `novapanda/node/*` · 脚本。

| 项 | 落点 |
|----|------|
| 静态官网 | `docs/` → `/var/www/novapanda-site`；`/` 出站，**不再** 302 → novapanda.io |
| 试用台 | `/playground` → uvicorn；导航「官网」=`/`，「试用台」=`/playground` |
| API | 无静态文件则 `@node` 反代（`/health` · `/.well-known` · `/docs` 等） |
| 控制台链接 | `console_render` / `console_data` / `dashboard`：站内相对路径；`endpoints.console`=`…/playground` |
| 路由 | `app.py` 增加 `GET /playground`（与原 `/` 同渲染，nginx 占根后兜底） |
| URL 助手 | `novapanda/node/public_urls.py`（`NOVAPANDA_PUBLIC_SITE` 可覆写） |
| 脚本 | `deploy/scripts/site-on-tencent.sh` · `remote-cutover.sh` · `restore-tencent-src.sh` |
| 文档 | `deploy/TENCENT_COEXIST.md` 主机名表已改为「本机静态官网」 |

**验收（已绿）**

```text
https://novapanda.suantokenai.online/            → 200 官网 title
https://novapanda.suantokenai.online/playground  → 200；href="/">官网
https://novapanda.suantokenai.online/health      → 200
https://suantokenai.online/ · /tianjin/          → 200（未动）
```

**红线（未破）**：TokenLab 根站与 `/tianjin` 未改 · 不起 Caddy · 结算仍 mock · CORE `TRANSITIONS` 未动

**运维注意**：曾误伤 `/opt/novapanda/src`（仅余 docs + 若干 py）；已用本机 zip 全量恢复并重建 `production.env`（ADMIN_TOKEN 已轮换）。之后更新优先 `restore-tencent-src.sh` / 可控 rsync，禁止对 `/opt/novapanda/src` 裸 `--delete` 整树。

**你侧未完成**：Namecheap 将 `node.novapanda.io` A 记录切到 `124.220.3.218`（备份站已可作镜像入口）
