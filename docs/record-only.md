# 机器人交换记录 · Record Only v1

本地参与者用自己的密钥，记录已经发生的资源交换。它可以记录对方提供了什么服务，不调用 ExchangeEngine，不生成 VDC，不要求对方安装 NovaPanda。单方签名能证明该密钥签过这段声明。现场履约、企业身份、对方同意、验收和付款均不在证明范围内。

## 首次体验

在仓库根目录和已激活的 Python 3.11+ 虚拟环境中运行。

```sh
python -m pip install -e ".[mcp]"
python demo/ai_record.py --index 7
```

首次运行从 [scikit-learn](https://github.com/scikit-learn/scikit-learn/tree/1.6.1/sklearn/datasets/data) 获取约 58 KB 的手写数字样本，固定版本并核对 SHA-256。样本来自 [UCI Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits)，作者 E. Alpaydin 与 C. Kaynak。最后 100 张留作测试。可用 `--image pixels.json` 输入自己的图像，按行提供 64 个 0 到 16 的灰度整数，黑底亮字。

本机临时启动两个 HTTP 服务。识别服务用五近邻分类返回预测数字，调用方计算请求与响应的摘要并签名，记录服务写入 SQLite。演示使用临时身份，服务在脚本退出时关闭，后续可用文件独立复验。运行时打印的目录包含以下文件。

- `evidence.json` 保留输入和输出，仅在本地。可用 `novapanda.hashing.result_hash_of_json` 对解析后的 JSON 复算摘要，与 event.evidence_hash 比较。
- `event.json` 是提交给 SDK 的事件，仅含描述、时间、编号、对方标识和摘要。
- `record.json` 是签名记录。执行 `np-record verify 路径/record.json` 或导入 [本地记录页](records.html) 查看。网页只显示原始声明，验签在 CLI 或 MCP 完成。

## 长期使用

启动本机节点。Windows PowerShell 示例：

```powershell
$env:NOVAPANDA_DB = "records.sqlite"
python -m uvicorn novapanda.node:create_app_from_config --factory --host 127.0.0.1 --port 8000
```

Linux 或 macOS 可先执行 `export NOVAPANDA_DB=records.sqlite`，再运行相同的 uvicorn 命令。未设置数据库路径时使用内存存储。

另开终端，激活同一虚拟环境。首次创建身份后请妥善保护密钥，默认文件为 `~/.novapanda/record.key`，不加密，不覆盖现有文件。可设置 `NOVAPANDA_RECORD_KEY` 为专用密钥路径，`NOVAPANDA_RECORD_URL` 为自建 HTTPS 节点。默认地址为 http://127.0.0.1:8000。

```sh
np-record init
np-record whoami
python demo/ai_record.py --configured-node
np-record get <记录ID>
```

## Python 与 API

```python
from novapanda.record_cli import record_client
from novapanda.hashing import result_hash_of_json

def log_exchange(trade_id, when, peer, sent, received, evidence):
    with record_client() as client:
        return client.record(external_trade_id=trade_id, occurred_at=when,
                             counterparty=peer, provided=sent, received=received,
                             evidence_hash=result_hash_of_json(evidence))
```

`occurred_at` 使用带时区的 ISO 时间。与对方共享读取权限时，counterparty 必须是其 Ed25519 agent_id。普通文本设备名只作标签。不要写入密钥、原始图像或敏感业务信息。节点能够读取事件字段。

| HTTP | 用途 |
|---|---|
| POST /records | 提交签名记录。请求身份须与 reporter 一致。相同内容重试返回原记录，复用同一身份和交易号提交不同数据返回 409。 |
| GET /records/{record_id} | 仅记录方和指定的对方公钥可读，其他身份返回 404。 |
| POST /records/verify | 传入完整记录，检查 ID 和单方签名。不查询存储。敏感数据优先本地验签。 |

写入、读取需使用 SDK 请求签名头，即使关闭旧交换流程的鉴权也适用。记录签名覆盖 canonical JSON 的 claim，记录 ID 为 [version, reporter, external_trade_id] 的规范 JSON 的 SHA-256 十六进制。格式见 [records.py](../novapanda/records.py)。独立验签不说明节点已经收录。公开部署前应配置请求限额、存储配额、访问控制和数据保留期。

## OpenClaw

将 [novapanda-record](../skills/novapanda-record/) 目录复制到 OpenClaw 工作区的 skills/ 下。让运行 Agent 的环境能从 PATH 找到 np-record，配置专用测试身份，重新打开会话。参考 [OpenClaw Skills](https://docs.openclaw.ai/tools/skills)。

试用指令：“请用 novapanda-record 离线复验我提供的 record.json，告诉我谁签了名。” 写入时请明确授权并提供事件 JSON，技能不会补造缺失的交易信息。

## MCP stdio

客户端配置示例。找不到可执行文件时，将 command 换成虚拟环境中 np-record-mcp 的绝对路径。写入和读取沿用 CLI 的身份和节点。使用 [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) 1.x 可选依赖。

```json
{"mcpServers":{"novapanda-records":{"command":"np-record-mcp","args":[]}}}
```

- record_exchange(event) 签署并提交事件，须授权该客户端使用本地密钥。
- get_record(record_id) 读取并检查返回记录。
- verify_record(record) 离线复验，不需要本地密钥。

客户端应保留写入工具的人工授权，对记录内容按不可信数据处理。
