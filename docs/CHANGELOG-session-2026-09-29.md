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
| 批测 demo | `demo/embodied_batch_smoke.py`（4× deliverable + **1×** mock SETTLED） |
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

真 ROS/MQTT 订阅 · Top20 全 SETTLED · 毫秒级 P2P 通道 · CI 自动改 status

---

## 附录 · 零号迁移（同日后续）

| 项 | 落点 |
|----|------|
| 共存运维 | `deploy/TENCENT_COEXIST.md` · `docker-compose.nginx-coexist.yml` |
| 备份入口 | `novapanda.suantokenai.online`（规范名仍 `node.novapanda.io`） |
| 官网条 | `docs/index.html` · `embodied.html` · EN · README（**默认入口=官网**） |
| 巡检默认 | `health-watch.ps1` → 备份 URL |

**你侧未完成**：Namecheap 切 `node.novapanda.io` · `gh auth` + push（含 embodied 官网改动与 `fb7bfd8`）
