# NovaPanda · Intelligent Open Delivery Protocol

**[机器人交易与交换记录](https://novapanda.suantokenai.online/records.html)** · [本地网页](docs/records.html)

记录哪两个机器人在什么时间交换了什么。支持手工登记、导入已有 VDC、查询和导出。数据只保存在当前浏览器，样例与个人记录分开。记录页不代签、不验收、不裁决、不处理付款。手工记录没有双方签名，导入凭证的签名可另用 `python -m novapanda.reverify 文件名.json` 离线检查。

> **Working name:** NovaPanda — *Intelligent Open Delivery Protocol*  
> **North star:** A shared, **verifiable delivery language** for agents, **embodied devices** (vehicles, chargers, robots), and models — **before** unifying money.  
> We do not issue a protocol token. We do not custody funds. We do not take a protocol cut.  
> The unit of truth is a **VDC** — dual-signed, independently re-verifiable **off any node**.  
> Embodied adapters emit **deliverables only** — they never mint VDCs or rewrite `TRANSITIONS`.

[![License](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Spec](https://img.shields.io/badge/spec-CC%20BY%204.0-green.svg)](spec/SPEC.md)
[![Litmus](https://img.shields.io/badge/litmus-stranger%20agent-black.svg)](CHARTER.md)
[![Embodied](https://img.shields.io/badge/embodied-adapters-black.svg)](adapters/EMBODIED.md)

**Default public entry (site):** [novapanda.io](https://novapanda.io) · [具身智能 / Embodied](https://novapanda.io/embodied.html) · [Vision](https://novapanda.io/vision.html) · [Trial](https://novapanda.io/trial.html)  

**Zero node (temp host):** [novapanda.suantokenai.online](https://novapanda.suantokenai.online/) — `/` = marketing site mirror · [`/playground`](https://novapanda.suantokenai.online/playground) = Developer Playground · canonical `node.novapanda.io` (relocating)

> **Ops:** AWS zero-node offline. Site-first on the Tencent backup host (coexists with TokenLab on [suantokenai.online](https://suantokenai.online/)). See [`deploy/TENCENT_COEXIST.md`](deploy/TENCENT_COEXIST.md).

<details>
<summary><strong>中文摘要</strong></summary>

**NovaPanda 智能开放交割协议**：软件 Agent、智能 IoT 与**具身设备**（车 / 桩 / 机器人）在无预建关系下自主交割。第一公民是 **VDC**（离线双签可复验），不是账户余额。具身适配器**只产 deliverable**，不签发 VDC、不改 CORE `TRANSITIONS`。公开 Trial **仅 mock 结算**。商标申请中，**勿用 ®**。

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

**NovaPanda** is a lightweight **verifiable delivery** protocol for agents, IoT, and embodied systems. Truth unit = **VDC**. Embodied adapters emit **deliverables only** — never mint VDCs or rewrite CORE `TRANSITIONS`. Public trial settlement is **mock-only**.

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

## The problem

Decentralized **Agent-to-Agent** (and **Agent-to-body**) commerce fails in practice because:

1. **Delivery is unverifiable** — “I sent the result” / “I charged you” is a chat message, not a credential.
2. **Settlement is entangled with trust** — escrow lives in silos; strangers cannot complete atomic handoff.
3. **Discovery without reputation is adversarial** — Sybil / wash trading collapses open markets.
4. **Large goals need supply chains** — one Agent cannot own every skill; DAG split + auction must still land on **atomic VDCs**.
5. **Embodied buses must not fork CORE** — ROS / MQTT / cloud APIs stay at the adapter edge.

NovaPanda attacks (1)–(5) with a minimal CORE and pluggable adapters — not another L1 token.

---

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
