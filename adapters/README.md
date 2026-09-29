# Community adapters · 生态适配器目录

> **规范说明**：[`docs/ecosystem-adapters.md`](../docs/ecosystem-adapters.md)  
> **具身设计**：[`EMBODIED.md`](EMBODIED.md)  
> **列表**：`python -m novapanda.ecosystem`  
> **纪律**：只翻译到 `surfaces` / SDK / Adopter；不改 CORE。

| slug | kind | status | 说明 |
|------|------|--------|------|
| openclaw | agent_host | reference | 车 × OpenClaw 结对 |
| mqtt_iot | work_fn | example | MQTT/传感器摘要 → deliverable |
| generic_engine | robot_bus | example | 配置驱动 Mock 具身引擎 |
| unitree_go2 | robot_bus | example | Go2 Mock/可选 ROS → deliverable |
| agibot_a2 | robot_bus | skeleton | 智元 · generic_engine |
| geekplus_amr | robot_bus | skeleton | Geek+ VDA5050 · Mock |
| huawei_mdc | robot_bus | skeleton | 华为 MDC 网关 · Mock |
| meituan_delivery | robot_bus | skeleton | 美团配送 · Mock |
| ros2 | robot_bus | skeleton | 指向 unitree_go2 / EMBODIED |

新增：复制 [`_template/`](_template/) 或 `python scripts/generate_vendor_skeletons.py --slug …` → PR。
