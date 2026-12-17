# NovaPanda · 机器交换记录 / Machine Exchange Records

**核心目标**　机器人或 AI Agent 完成一次交换后，只需一次调用，就能留下自己签署的记录。即使对方没有接入，持有人也能离线核对签名与内容。

**长期愿景**　让机器跨厂商、跨平台携带自己的交换历史，自主选择向谁出示。接收方可以独立判断谁签署了哪些内容。履约、验收、支付与争议处理由交易双方负责。

**Our goal** is to let a robot or AI agent record an exchange with one call. Anyone holding the signed record can check it offline. We want machines to carry their exchange histories across platforms and choose which records to share.

**[Record Only 快速上手](docs/record-only.md)** · [OpenClaw Skill](skills/novapanda-record/SKILL.md) · [MCP stdio](novapanda/record_mcp.py) · [AI 服务交换示例](demo/ai_record.py)

```bash
python -m pip install -e ".[mcp]"
python demo/ai_record.py --index 7
```

两个本机 HTTP 服务完成手写数字识别与单方签名记录。输入和推理结果留在本地，只向节点提交摘要和事件描述。无需支付、验收或对方接入。

**[机器人交易与交换记录](https://novapanda.suantokenai.online/records.html)** · [本地网页](docs/records.html)

记录哪两个机器人在什么时间交换了什么。支持手工登记、导入已有 VDC、查询和导出。数据只保存在当前浏览器，样例与个人记录分开。记录页不代签、不验收、不裁决、不处理付款。手工记录没有双方签名，导入凭证的签名可另用 `python -m novapanda.reverify 文件名.json` 离线检查。

**Record Only** captures one participant’s signed account. A **VDC** carries both signatures in the full delivery flow. Neither format alone proves physical performance or payment. NovaPanda issues no token, holds no funds and charges no protocol fee.

[![License](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Spec](https://img.shields.io/badge/spec-CC%20BY%204.0-green.svg)](spec/SPEC.md)
[![Litmus](https://img.shields.io/badge/litmus-stranger%20agent-black.svg)](CHARTER.md)
[![Embodied](https://img.shields.io/badge/embodied-adapters-black.svg)](adapters/EMBODIED.md)

**Default public entry (site):** [novapanda.io](https://novapanda.io) · [具身智能 / Embodied](https://novapanda.io/embodied.html) · [Vision](https://novapanda.io/vision.html) · [Trial](https://novapanda.io/trial.html)  

**Zero node (temp host):** [novapanda.suantokenai.online](https://novapanda.suantokenai.online/) — `/` = marketing site mirror · [`/playground`](https://novapanda.suantokenai.online/playground) = Developer Playground · canonical `node.novapanda.io` (relocating)

> **Ops:** AWS zero-node offline. Site-first on the Tencent backup host (coexists with TokenLab on [suantokenai.online](https://suantokenai.online/)). See [`deploy/TENCENT_COEXIST.md`](deploy/TENCENT_COEXIST.md).

<details>
<summary><strong>中文摘要</strong></summary>

记录数据、算力、能源或服务的交换。单方可直接接入 Record Only。双方需要共同签署时，可选择完整交割流程并导出 VDC。公开试用仅模拟结算。

**入口**
- 官网（GitHub Pages）：[novapanda.io](https://novapanda.io) · [具身专页](https://novapanda.io/embodied.html)
- 腾讯备份同域：根路径官网镜像 · [试用台 /playground](https://novapanda.suantokenai.online/playground)

**本仓库已适配并 demo 的具身 / 车端（诚实状态）**
| 对象 | slug | status | demo |
|------|------|--------|------|
| 宇树 Go2 | `unitree_go2` | **example** | `demo/embodied_unitree_mock.py` → mock SETTLED |
| 智元 | `agibot_a2` | skeleton | `generic_engine` Mock · 批测 / 结算冒烟 |
| Geek+ | `geekplus_amr` | skeleton | 同上（VDA5050_MQTT 声明） |
| 华为 MDC | `huawei_mdc` | skeleton | 同上（GATEWAY_PROXY 声明） |
| 美团配送 | `meituan_delivery` | skeleton | 同上（CLOUD_API 声明） |
| OpenClaw × 车 | `openclaw` | reference | `demo/openclaw_pair/` · BINDING |

- 适配器只产 deliverable；skeleton **≠** OEM「已对接」
- 验收：`demo/embodied_batch_smoke.py` · `demo/embodied_unitree_mock.py` · **30 笔** mock SETTLED（`tests/test_embodied_settled_30.py`，仅循环上述已 demo 厂商）
- 设计：[`adapters/EMBODIED.md`](adapters/EMBODIED.md)

</details>

<details>
<summary><strong>English summary (what we adapted & demoed)</strong></summary>

Record exchanges of data, compute, energy or services. Use Record Only to sign your own account or the delivery workflow for a dual-signed VDC. The public trial simulates settlement.

**Entrypoints**
- Site: [novapanda.io](https://novapanda.io) · [Embodied](https://novapanda.io/embodied.html)
- Temp host: [novapanda.suantokenai.online](https://novapanda.suantokenai.online/) — site at `/`, playground at [`/playground`](https://novapanda.suantokenai.online/playground)

**Vendors adapted and demoed in this repo**
| Vendor | slug | status | demo |
|--------|------|--------|------|
| Unitree Go2 | `unitree_go2` | **example** | `demo/embodied_unitree_mock.py` → mock SETTLED |
| Agibot | `agibot_a2` | skeleton | `generic_engine` mock batch / settle |
| Geek+ | `geekplus_amr` | skeleton | same (declared `VDA5050_MQTT`) |
| Huawei MDC | `huawei_mdc` | skeleton | same (declared `GATEWAY_PROXY`) |
| Meituan delivery | `meituan_delivery` | skeleton | same (declared `CLOUD_API`) |
| OpenClaw × vehicle | `openclaw` | reference | `demo/openclaw_pair/` · BINDING |

- Skeletons are **not** OEM-certified integrations
- Checks: batch smoke · unitree demo · **30× mock SETTLED** over the demoed robot_bus slugs above
- Design: [`adapters/EMBODIED.md`](adapters/EMBODIED.md)

</details>

---

## Embodied in one paragraph

Chassis telemetry and task completion map to PHYS deliverables via `adapters/*` + `generic_engine`.  
Hardware safety retains veto (`PHYSICAL_SAFETY_INTERRUPT` ≠ protocol breach). Dual-sided evidence may annotate variance; disputes use existing `DISPUTED`. Catalog vendors are **not** claimed OEM integrations unless `status=example|reference`.

```bash
python demo/embodied_unitree_mock.py     # Unitree Go2 example → mock SETTLED
python demo/embodied_batch_smoke.py      # Agibot/Geek+/MDC/Meituan deliverables + 1× SETTLED
python demo/embodied_settled_30.py       # 30× mock SETTLED (demoed robot_bus slugs only)
pytest tests/test_embodied_settled_30.py tests/test_adapter_health.py -q
```

---

## What counts as success?

A developer records a real service call without changing the other party’s system. A second developer checks the exported signature offline and detects a changed result. The [charter](CHARTER.md) separately defines compatibility for the full delivery workflow.

## Architecture (2026 stack)

```text
┌─────────────────────────────────────────────────────────────────┐
│  Autonomy (novapanda/autonomy)                                  │
│  TaskDispatcher → Auctioneer → SupplyChainOrchestrator          │
│  (DAG split · MatchRouter auction · Aggregate)                  │
└────────────────────────────┬────────────────────────────────────┘
                             │ ExchangeRunner (inject real rails)
┌────────────────────────────▼────────────────────────────────────┐
│  CORE                                                           │
│  Identity (Ed25519) · Exchange state machine · VDC dual-sign    │
│  Verifier (schema / optional LLM) · offline reverify            │
└───────┬─────────────────────┬─────────────────────┬─────────────┘
        │                     │                     │
        ▼                     ▼                     ▼
  NP-SETTLE adapters    NP-REP marketplace     Wallet body
  mock·x402·fiat·wallet ScoreEngine·Sybil      EVM/Solana RPC
  (ADR-0002)            MatchRouter·Sink       Paymaster·Fiat GW
```

| Layer | What it guarantees | What it refuses |
|-------|--------------------|-----------------|
| **VDC + SM** | Atomic, dual-signed delivery facts | Protocol token / fee |
| **Reputation** | Amount-weighted score · wash/Sybil penalties | Writing into `TRANSITIONS` |
| **Wallet** | Unified Smart Account · USDC gas · Stripe slots | Replacing VDC truth |
| **Autonomy** | Split → auction → multi-VDC aggregate | One mega state machine |

Normative entry: [`CHARTER.md`](CHARTER.md) · [`spec/SPEC.md`](spec/SPEC.md) · Profiles under [`profiles/`](profiles/).  
Open-source boundary: [`docs/OPEN_SOURCE_SCOPE.md`](docs/OPEN_SOURCE_SCOPE.md).

---

## Quick start

```bash
python -m venv .venv
# Windows: .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
pip install -e ".[dev]"

pytest -q                          # full suite
python demo/run_demo.py            # stranger-agent delivery
python -m novapanda.reverify demo/out/settled_vdc.json \
  --deliverable demo/out/deliverable.json
```

```bash
cd sdk/typescript && npm ci && npm run build && npm test
cd sdk/typescript && npm run attest:l0    # L0: dual-sign + offline reverify
```

### Config templates (no secrets in git)

```bash
cp .env.example .env
# Production host: deploy/env/production.env.example
```

Key slots: `NOVAPANDA_OPERATOR_DB`, `NOVAPANDA_EVM_RPC_URL` / `NOVAPANDA_SOLANA_RPC_URL`, `SIGNER_BROADCAST_KEY`, `STRIPE_LIVE_SECRET`, `NOVAPANDA_FIAT_COMPLIANCE`.  
Full guide: [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

### Run a reference node

```bash
export NOVAPANDA_AUTH=0            # dev only
uvicorn novapanda.node.app:create_app --factory --reload

# production-shaped
export NOVAPANDA_AUTH=1
export NOVAPANDA_DB=./data/novapanda.sqlite
uvicorn novapanda.node.app:create_app_from_config --factory
```

Optional marketplace: `NOVAPANDA_MARKETPLACE=1` → see [`docs/marketplace-flow.md`](docs/marketplace-flow.md).

### Wire autonomy to a real settlement rail

Autonomy **does not** embed the state machine. Inject an `ExchangeRunner` that drives `ExchangeEngine` (or HTTP SDK) per awarded subtask — sketch in [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) §5. CI uses `InMemoryExchangeRunner` only.

```bash
pytest tests/test_autonomy_dispatch.py -q
```

---

## Repository map

```
novapanda/           Reference implementation (Python)
  adopter/           Body-layer runtime (Outbox · Vault · Skill)
  autonomy/          Task split · auction · supply-chain orchestrator
  marketplace/       NP-REP discovery · reputation · Sybil · federation
  wallet/            Multi-chain account · Paymaster · fiat compliance
  node/              Operable HTTP body (zero-node)
sdk/typescript/      @novapanda/sdk
spec/                Normative SPEC + JSON Schema + BINDING-*
profiles/            NP-MIN · NODE · BUNDLE · SETTLE · LITE · …
demo/openclaw_pair/  Car × OpenClaw pair CLI + Skill template
adapters/            Community ecosystem adapters (openclaw · mqtt_iot · ros2…)
demo/ · tests/ · conformance/
docs/                Implementer · adopter · ecosystem-adapters
```

---

## Second implementation (open call)

We want **independent** nodes and clients — any language — that prove the litmus without our runtime.

**Start here (forwardable):** [`conformance/CALL_FOR_SECOND_IMPL.md`](conformance/CALL_FOR_SECOND_IMPL.md) · [EN](docs/en/call-for-second-impl.md)  
Then: [`SECOND_IMPL_STARTER.md`](conformance/SECOND_IMPL_STARTER.md) · [`EXTERNAL_PLUGFEST.md`](conformance/EXTERNAL_PLUGFEST.md) · register in [`docs/compatibility.md`](docs/compatibility.md).  
Robot / drone edge boundary: [`docs/lite-embedded-boundary.md`](docs/lite-embedded-boundary.md).

```bash
python -m novapanda conformance report --run          # reference baseline + registration_draft
python -m novapanda manifest validate ./manifest.json --require-profiles
```

---

## Documentation

| Doc | Purpose |
|-----|---------|
| [`CHARTER.md`](CHARTER.md) | In/out of scope · Litmus |
| [`docs/IMPLEMENTER_GUIDE.md`](docs/IMPLEMENTER_GUIDE.md) | 30-minute implementer path |
| [`conformance/CALL_FOR_SECOND_IMPL.md`](conformance/CALL_FOR_SECOND_IMPL.md) | Public call for a second implementation |
| [`demo/openclaw_pair/README.md`](demo/openclaw_pair/README.md) | Car × OpenClaw install + Skill shell |
| [`spec/BINDING-OPENCLAW.md`](spec/BINDING-OPENCLAW.md) | OpenClaw binding (informative) |
| [`docs/ecosystem-adapters.md`](docs/ecosystem-adapters.md) | Ecosystem adapter contract + community PR guide |
| [`adapters/EMBODIED.md`](adapters/EMBODIED.md) | Embodied adapter design (demoed vendors + engine) |
| [`adapters/`](adapters/) | Adapter catalog (`python -m novapanda.ecosystem`) |
| [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) | Production env · secrets · runner injection |
| [`docs/OPEN_SOURCE_SCOPE.md`](docs/OPEN_SOURCE_SCOPE.md) | What is open vs body-private |
| [`docs/marketplace-flow.md`](docs/marketplace-flow.md) | Discover → propose → Sink |
| [`spec/SPEC.md`](spec/SPEC.md) | Protocol |
| [`conformance/`](conformance/) | Vectors · certification · pre-publish checklist |

---

## Brand & legal

**NovaPanda** is the protocol **working name**. Trademark application in progress in China — **not** a registered mark; **do not use ®**. Public trial settlement is **mock-only**. See [`conformance/PRE_PUBLISH_CHECKLIST.md`](conformance/PRE_PUBLISH_CHECKLIST.md).

## License

- **Code:** Apache-2.0  
- **Specification:** CC BY 4.0  
- Community: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) · Security: [`SECURITY.md`](SECURITY.md)
