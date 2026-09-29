# Unitree Go2 · Embodied Body Adapter

> **纪律**：只产出 deliverable/evidence；**不**签发 VDC；设备态 ≠ Exchange `state`。  
> **依赖**：默认 **MockBackend**（无 ROS）；真机需系统安装 ROS 2 + `rclpy`（optional）。

## Layout

```text
adapters/unitree_go2/
  __init__.py
  base.py          # EmbodiedBodyAdapter Protocol / ABC
  backend.py       # MockBackend · optional Ros2Backend (soft import)
  adapter.py       # UnitreeGo2Adapter
  plugin.py        # work_fn for ProviderAdapter
  manifest.json
  README.md
demo/embodied_unitree_mock.py
```

## Quick mock demo

```bash
python demo/embodied_unitree_mock.py
```

## Optional ROS 2

```bash
# system: source /opt/ros/$ROS_DISTRO/setup.bash
pip install -e ".[ros2]"   # marker only; rclpy comes from ROS distro
```

`Ros2Backend` soft-imports `rclpy`; ImportError → clear message, use MockBackend.
