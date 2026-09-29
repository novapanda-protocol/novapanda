"""ProviderAdapter work_fn bridge for generic embodied manifests."""

from __future__ import annotations

from typing import Any, Optional

from .adapter import GenericEmbodiedAdapter


def build_deliverable(
    request: dict[str, Any],
    *,
    adapter: Optional[GenericEmbodiedAdapter] = None,
    slug: Optional[str] = None,
) -> dict[str, Any]:
    """Map exchange request → physical completion → deliverable."""
    if adapter is None:
        if not slug:
            raise ValueError("slug or adapter required")
        body = GenericEmbodiedAdapter.from_slug(slug)
    else:
        body = adapter
    task_id = str(request.get("task_id") or request.get("exchange_id") or "task-1")
    kind = str(request.get("task_kind") or "arrive")
    if kind == "charge" and "charge" not in task_id.lower():
        task_id = f"charge-{task_id}"
    evidence = body.await_physical_completion(
        task_id, timeout=float(request.get("timeout") or 30)
    )
    if kind == "charge":
        evidence = dict(evidence)
        evidence["kind"] = "charge"
    return body.to_deliverable(evidence)
