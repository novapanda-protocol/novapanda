# ros2（骨架）

**占坑索引**：可运行的 Go2 身体适配器见 [`../unitree_go2/`](../unitree_go2/)（默认 MockBackend；`rclpy` 可选软加载）。

拟定映射（待其他厂商复用同一契约）：

| ROS2 | NovaPanda |
|------|-----------|
| Service / Action 完成事件 | `deliverable` 证据字段 |
| Node 持钥旁路进程 | `AdopterRuntime` / SDK |
| Topic 名 `idle/busy` | **不得**写入 Exchange `state` |

```bash
python demo/embodied_unitree_mock.py
```

社区 PR 欢迎；合并前须通过 `adapter_author_checklist` 且不引入强制 ROS 依赖到 CORE 包。
