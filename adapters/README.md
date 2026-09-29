# Community adapters · 生态适配器目录

> **规范说明**：[`docs/ecosystem-adapters.md`](../docs/ecosystem-adapters.md)  
> **具身设计**：[`EMBODIED.md`](EMBODIED.md)  
> **列表**：`python -m novapanda.ecosystem`  
> **纪律**：只翻译到 `surfaces` / SDK / Adopter；不改 CORE。

## 本仓库已适配并 demo

| slug | kind | status | 说明 |
|------|------|--------|------|
| unitree_go2 | robot_bus | **example** | 宇树 Go2 · Mock SETTLED demo |
| agibot_a2 | robot_bus | skeleton | 智元 · generic_engine Mock |
| geekplus_amr | robot_bus | skeleton | Geek+ · VDA5050 声明 · Mock |
| huawei_mdc | robot_bus | skeleton | 华为 MDC 网关 · Mock |
| meituan_delivery | robot_bus | skeleton | 美团配送 · CLOUD_API 声明 · Mock |
| openclaw | agent_host | reference | OpenClaw × 车结对 |

```bash
python demo/embodied_unitree_mock.py     # Go2 example SETTLED
python demo/embodied_batch_smoke.py      # 4× skeleton deliverable + 1× SETTLED
python demo/embodied_settled_30.py       # 30× mock SETTLED（仅上表 robot_bus）
pytest tests/test_embodied_settled_30.py -q
```

## 基础设施

| slug | kind | status | 说明 |
|------|------|--------|------|
| mqtt_iot | work_fn | example | MQTT/传感器摘要 → deliverable |
| generic_engine | robot_bus | example | 配置驱动 Mock 具身引擎 |
| ros2 | robot_bus | skeleton | 指向 unitree_go2 / EMBODIED |

可选增量占坑（**非本阶段 demo 成果**）：`top20_catalog.json` + `scripts/generate_vendor_skeletons.py --from-catalog`。
