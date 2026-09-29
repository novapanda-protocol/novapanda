# Community adapters · 生态适配器目录

> **规范说明**：[`docs/ecosystem-adapters.md`](../docs/ecosystem-adapters.md)  
> **具身设计**：[`EMBODIED.md`](EMBODIED.md)  
> **Top20 清单**：[`top20_catalog.json`](top20_catalog.json)  
> **列表**：`python -m novapanda.ecosystem`  
> **纪律**：只翻译到 `surfaces` / SDK / Adopter；不改 CORE。

## 基础设施

| slug | kind | status | 说明 |
|------|------|--------|------|
| openclaw | agent_host | reference | 车 × OpenClaw 结对 |
| mqtt_iot | work_fn | example | MQTT/传感器摘要 → deliverable |
| generic_engine | robot_bus | example | 配置驱动 Mock 具身引擎 |
| ros2 | robot_bus | skeleton | 指向 unitree_go2 / EMBODIED |

## Top20 具身目录（1 example + 19 skeleton）

| slug | bus | status |
|------|-----|--------|
| unitree_go2 | ROS2_DDS | **example** |
| agibot_a2 · boston_dynamics_spot · figure_02 · ubtech_walker · fourier_gr1 · xiaomi_cyberone · agility_digit · deep_robotics_x30 · limx_dynamics · galbot | ROS2_DDS | skeleton |
| geekplus_amr · hai_robotics · quicktron_amr | VDA5050_MQTT | skeleton |
| huawei_mdc · neolix_vehicle · xpeng_robotaxi | GATEWAY_PROXY | skeleton |
| meituan_delivery · tesla_optimus · pudu_delivery | CLOUD_API | skeleton |

完整表见 `EMBODIED.md` §5。骨架 = 占坑 + Mock，**≠ OEM 已对接**。

```bash
python scripts/generate_vendor_skeletons.py --from-catalog
python demo/embodied_batch_smoke.py   # 19× deliverable + 1× mock SETTLED
python demo/embodied_settled_30.py    # 30× mock SETTLED (Top20 cycle)
python demo/embodied_unitree_mock.py  # example SETTLED
pytest tests/test_embodied_settled_30.py -q
```
