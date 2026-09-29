# Embodied Body Adapters · 设计（informative）

> **状态**：v0.2 · 2026-09-29  
> **现象**：多厂商具身设备要进 NovaPanda，但不能每人一套状态机 / 假「已对接」。  
> **标准**：适配器只产 deliverable；VDC / Exchange 归 CORE；登记进 `adapters/<slug>/`。  
> **动作**：扩展 manifest 可选字段 + `generic_engine`（配置驱动 Mock）+ 少量 skeleton + 安全/双侧证据/时延契约。  
> **落地层**：`adapters/` · `novapanda.ecosystem` · demo/tests · **不改** CORE SM。  
> **配套**：[`docs/ecosystem-adapters.md`](../docs/ecosystem-adapters.md) · [`unitree_go2/`](unitree_go2/) · [`lite-embedded-boundary.md`](../docs/lite-embedded-boundary.md)

本文即具身适配器规范真源（**不**另建平行 `adapters/SPEC.md`）。

**对外叙事入口：** 官网 [novapanda.io](https://novapanda.io)（默认）· [具身专页](https://novapanda.io/embodied.html) · Git README 中文摘要。  
**零号：** 临时 `novapanda.suantokenai.online` · 规范名 `node.novapanda.io`（迁移中）。

---

## 1. 目标与非目标

### 目标（本阶段）

1. 统一身体接口（与 `unitree_go2.EmbodiedBodyAdapter` 同形）。  
2. Manifest 可声明总线类型与 mock 默认遥测，供 **配置驱动引擎** 使用。  
3. **Top20 目录占坑**：1 example（unitree）+ 19 skeleton（`top20_catalog.json` + 脚本）；不宣称 OEM 已对接。  
4. Demo：批测 **全部** Top20 skeleton 的 deliverable 形状；CI/脚本另跑 **30 笔 mock SETTLED**（循环目录，非 OEM 认证）。  
5. 契约补齐：物理安全一票否决 · 双侧 Evidence 形状 · 时延分层（informative）· 最小遥测降级 · 健康断言 CI。### 非目标

- 不签发 VDC；不改 `TRANSITIONS`。  
- 适配器不得把交易直接打成 `DISPUTED`（争议走 CORE 既有 `dispute()`）。  
- 不强制 `rclpy` / `paho-mqtt` 进 CORE 依赖。  
- 不宣称 Top20「已对接」；skeleton 仅占坑（目录可满 20，不等于 OEM 认证）。  
- 不做 20×全生命周期 SETTLED 表演。  
- 不新建 `adapters/manifests/` 平行目录。  
- 本阶段不实现毫秒级 P2P 实时通道。

---

## 2. 分层

```text
adapters/<slug>/manifest.json     # 登记 + 可选 embodied 字段
        │
        ▼
adapters/generic_engine/          # 读 manifest → Mock/可选总线后端
        │  extract / await / to_deliverable / dispatch(locked)
        ▼
ProviderAdapter / SDK.deliver     # 签名与 Exchange
        ▼
CORE VDC · reverify · (可选) dispute → DISPUTED
```

| 组件 | 职责 |
|------|------|
| `EmbodiedBodyAdapter` | 接口契约（`generic_engine/base`） |
| `GenericEmbodiedAdapter` | 按 manifest.`bus_type` + `mock_default` 驱动 |
| 专用适配器（unitree_go2） | 可覆盖引擎；保持 example 地位 |
| ecosystem registry | 列出所有 slug；不解析总线细节 |

---

## 3. Manifest 扩展（加性、可选）

保留现有 MUST：`slug` · `title` · `kind` · `status` · `maintainer` · `settlement_note`。

**新增可选（embodied）：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `bus_type` | string | `ROS2_DDS` \| `VDA5050_MQTT` \| `GATEWAY_PROXY` \| `CLOUD_API` \| `MOCK` |
| `telemetry_mapping` | object | 逻辑名 → topic/endpoint 提示（skeleton 可为占位） |
| `supported_capabilities` | string[] | 如 `charging_service` · `physical_transport` |
| `mock_default` | object | 无硬件时的遥测/完成种子 |
| `deliverable_profile` | string | `energy.electric.dc` \| `actuation.robot.task` |
| `service_latency_class` | string | `REALTIME_P2P` \| `ASYNC_BATCH`（见 §10） |
| `variance_threshold` | number/string | 双侧计量相对偏差上限（默认 `0.05`） |

`status` 纪律：

| status | 含义 |
|--------|------|
| `reference` / `example` | 有代码路径可跑（unitree_go2） |
| `skeleton` | 仅 manifest + 引擎 Mock；Topic 未实测 |
| `outdated` | 健康断言失败后由维护者标记；**CI 不自动改写文件** |
| `deprecated` | 不再维护 |

---

## 4. Generic Engine 行为

路径：`adapters/generic_engine/`

```text
from_manifest(slug|path) -> GenericEmbodiedAdapter
  backend = MockManifestBackend(mock_default, bus_type)
  # 未来：bus_type==ROS2_DDS 且 rclpy 可用 → 可选后端（本阶段可不实现真订阅）
```

接口（与 unitree 对齐）：

- `extract_telemetry() -> dict`（最小字段 + 优雅降级）
- `await_physical_completion(task_id, timeout) -> evidence`
- `to_deliverable(evidence) -> dict`（C1 禁 float → 字符串化；可附双侧字段）
- `dispatch_command(intent)`：仅 `locked=True`；**Intent Suggestion**（见 §8）
- `compare_evidence(provider, consumer) -> report`（本地比对，不改 SM）

`to_deliverable` 按 `deliverable_profile`：

- `energy.electric.dc` → `session_id` / `kwh_delivered` / `meter_signature` + `embodied{}`
- `actuation.robot.task` → `task_id` / `completion_proof` / `duration_secs` + `embodied{}`

可选附带（不替代 PHYS 必填）：`counterparty_evidence` · `variance_threshold` · `variance` · `variance_exceeded` · `interrupt_reason`。

---

## 5. Top20 厂商目录（配置占坑）

真源清单：[`top20_catalog.json`](top20_catalog.json)。生成增量：

```bash
python scripts/generate_vendor_skeletons.py --from-catalog
```

| # | slug | bus_type | status |
|---|------|----------|--------|
| 1 | `unitree_go2` | ROS2_DDS | **example** |
| 2 | `agibot_a2` | ROS2_DDS | skeleton |
| 3 | `geekplus_amr` | VDA5050_MQTT | skeleton |
| 4 | `huawei_mdc` | GATEWAY_PROXY | skeleton |
| 5 | `meituan_delivery` | CLOUD_API | skeleton |
| 6 | `boston_dynamics_spot` | ROS2_DDS | skeleton |
| 7 | `figure_02` | ROS2_DDS | skeleton |
| 8 | `tesla_optimus` | CLOUD_API | skeleton |
| 9 | `ubtech_walker` | ROS2_DDS | skeleton |
| 10 | `fourier_gr1` | ROS2_DDS | skeleton |
| 11 | `xiaomi_cyberone` | ROS2_DDS | skeleton |
| 12 | `agility_digit` | ROS2_DDS | skeleton |
| 13 | `deep_robotics_x30` | ROS2_DDS | skeleton |
| 14 | `limx_dynamics` | ROS2_DDS | skeleton |
| 15 | `galbot` | ROS2_DDS | skeleton |
| 16 | `pudu_delivery` | CLOUD_API | skeleton |
| 17 | `hai_robotics` | VDA5050_MQTT | skeleton |
| 18 | `quicktron_amr` | VDA5050_MQTT | skeleton |
| 19 | `neolix_vehicle` | GATEWAY_PROXY | skeleton |
| 20 | `xpeng_robotaxi` | GATEWAY_PROXY | skeleton |

总线覆盖：`ROS2_DDS` · `VDA5050_MQTT` · `GATEWAY_PROXY` · `CLOUD_API` 四类均有条目；运行时本阶段仍为 **Mock**（`bus_type` 声明用）。

另有基础设施目录（**不计入** Top20）：`generic_engine`（引擎）· `ros2`（指针 skeleton）。

禁止默认把上述 skeleton 标成 `example`；**不做** 20×SETTLED。

---

## 6. 验收

| 项 | 命令 / 断言 |
|----|-------------|
| 单测引擎 | `pytest tests/test_generic_engine.py` |
| 健康断言 | `pytest tests/test_adapter_health.py` |
| unitree 回归 | `pytest tests/test_unitree_go2_adapter.py` |
| 批测 deliverable | demo 对 skeleton+example 跑 extract→deliverable+PHYS 字段 |
| 一笔 SETTLED | demo 或单测：generic/unitree × mock |
| 登记 | `python -m novapanda ecosystem list` 含新 slug |
| CI | 无 rclpy/mqtt 硬依赖；健康失败即红，**不写回** manifest |

---

## 7. 明确不做

- 真 ROS/MQTT 订阅实现  
- 20 家「OEM 已对接」宣称（skeleton 占坑 ≠ 认证）  
- 把 30× mock SETTLED 解读为真机联调通过  
- Pydantic 作为传输依赖  
- 平行 `adapters/SPEC.md` / `adapters/base.py`（真源=本文 + `generic_engine`）  
- CI 自动把 status 改成 `OUTDATED_…`  
- 适配器越权进入 `DISPUTED`

---

## 8. 物理安全权责（Safety Override）

**现象**：协议意图与底盘急停冲突时，若协议越权，会造成人身/设备事故。  
**标准**：硬件安全闭环优先级高于协议。  
**动作**：契约声明 + evidence 编码中断原因。  
**落地层**：`EMBODIED.md` · `dispatch_command` docstring · evidence.`interrupt_reason`。

1. `dispatch_command(intent)` **仅**为底盘 **Intent Suggestion**（意图建议），不是硬实时安全指令。  
2. 激光雷达急停、BMS 保护、跌落检测等 **原生安全回路** 拥有 **一票否决权**；协议 **不得** 侵入或覆盖该闭环。  
3. 因安全否决导致任务中断时，evidence / deliverable 使用：
   - `kind` / `interrupt_reason` = `PHYSICAL_SAFETY_INTERRUPT`
   - `protocol_breach` = `false`（**不视为协议违约**）
4. 适配器 **不得** 因此自行改写 Exchange 状态；是否退款/争议由上层按既有 SM 处理。

---

## 9. 双侧物理证据（与 DISPUTED 边界）

**现象**：充电/搬运等需双方计量，单方自证易作弊。  
**标准**：deliverable 可携带双侧 Evidence；争议走 CORE。  
**动作**：`compare_evidence` + 可选字段；超阈只标注。  
**落地层**：`generic_engine` · 既有 `Exchange.dispute()`（`VERIFIED → DISPUTED`）。

```text
Provider evidence ─┐
                   ├─→ to_deliverable（可含 counterparty_evidence + variance*）
Consumer evidence ─┘         │
                             ▼
                    SDK.deliver → VDC（DELIVERED）
                             ▼
                    verify → VERIFIED
                             ▼
              任一方不服 / 超阈策略触发 → dispute() → DISPUTED
```

| 允许 | 禁止 |
|------|------|
| deliverable 含 `counterparty_evidence`、`variance_threshold`、`variance`、`variance_exceeded` | 适配器发明状态名 `DISPUTE` |
| 本地 `compare_evidence()` 返回报告，供 SDK/应用决定是否 `dispute()` | 在 `to_deliverable` 内「拒绝发 VDC」或改 `TRANSITIONS` |
| 默认相对阈值 `0.05`（5%），manifest 可覆盖 | 把 variance 检查塞进 CORE 物理校验必填 |

计量键优先：`kwh_delivered`（energy）或约定的 `quantity` / `duration_secs`。

---

## 10. 时延分层（ServiceLatencyClass）

**informative**（本阶段不实现 P2P 运行时）。

| 类 | 量级 | 用途 | 结算路径 |
|----|------|------|----------|
| `REALTIME_P2P` | 毫秒 | 路权、近场避让 | 本地先避让；事后批量 Evidence 再进链 |
| `ASYNC_BATCH` | 分钟+ | 充电、算力、长途搬运 | 标准异步 Exchange / 广播 |

Manifest 可选 `service_latency_class`；缺省按 `ASYNC_BATCH` 理解。适配器健康断言只检查枚举合法，不测时延。

---

## 11. 最小遥测与优雅降级

**Minimum Viable Telemetry**（核心逻辑名）：

- `battery_pct` · `location` · `task_status`（`device_state` 可映射为 task_status）

规则：

1. 禁止把厂商深层非标 API 当作硬依赖。  
2. 缺字段 → 填 `"UNKNOWN"`（或 `null` 不进 C1 关键），并在 telemetry.`warnings` 追加 `API_DEPRECATED_WARNING`。  
3. **不得**因非核心字段缺失而 Crash 整个适配器。

---

## 12. 适配器健康断言（CI）

`tests/test_adapter_health.py`：

- 遍历 `adapters/*/manifest.json`（跳过 `_template`）  
- MUST 字段存在；`settlement_note` 诚实  
- 对声明 `bus_type` 或 `kind=robot_bus` 且非纯 pointer skeleton：能 `extract → await → to_deliverable`（generic Mock 或专用入口）  
- 失败 = CI 红 + 日志提示维护者考虑将 `status` 标为 `outdated`  
- **禁止**测试进程写回 manifest

---

*设计优先 · 配置驱动 · skeleton 诚实 · 安全高于协议意图*
