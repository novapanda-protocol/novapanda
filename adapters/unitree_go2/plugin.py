"""ProviderAdapter work_fn bridge for Unitree Go2 mock body."""

from __future__ import annotations

from typing import Any, Optional

from .adapter import UnitreeGo2Adapter


def build_deliverable(
    request: dict[str, Any],
    *,
    adapter: Optional[UnitreeGo2Adapter] = None,
) -> dict[str, Any]:
    """Map exchange request → physical completion → deliverable.

    ``request`` may include ``task_id`` / ``task_kind`` (charge|arrive).
    """
    body = adapter or UnitreeGo2Adapter()
    task_id = str(request.get("task_id") or request.get("exchange_id") or "task-1")
    kind = str(request.get("task_kind") or "charge")
    if kind == "charge" and "charge" not in task_id.lower():
        task_id = f"charge-{task_id}"
    evidence = body.await_physical_completion(task_id, timeout=float(request.get("timeout") or 30))
    return body.to_deliverable(evidence)
