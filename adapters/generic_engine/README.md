# Generic embodied engine

> Design: [`../EMBODIED.md`](../EMBODIED.md)

Configuration-driven `EmbodiedBodyAdapter` for skeleton (and simple) vendors.
Reads `adapters/<slug>/manifest.json` → Mock telemetry / deliverable. **Does not** mint VDC.

```python
from adapters.generic_engine import GenericEmbodiedAdapter

body = GenericEmbodiedAdapter.from_slug("agibot_a2")
evidence = body.await_physical_completion("task-1")
deliverable = body.to_deliverable(evidence)
```

Real ROS2 / MQTT backends are deferred; `bus_type` is declarative only in this phase.

Contract extras (see EMBODIED.md §8–§12): Intent Suggestion + safety interrupt,
dual-evidence annotation (not DISPUTED), min-telemetry degrade, health CI.
