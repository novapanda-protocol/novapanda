"""Shared embodied body adapter contract — deliverable only, never mint VDC."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Iterable, Optional

# --- Physical safety / interrupt (see adapters/EMBODIED.md §8) ---
PHYSICAL_SAFETY_INTERRUPT = "PHYSICAL_SAFETY_INTERRUPT"
API_DEPRECATED_WARNING = "API_DEPRECATED_WARNING"

# Minimum Viable Telemetry logical names (§11)
MIN_TELEMETRY_KEYS: tuple[str, ...] = ("battery_pct", "location", "task_status")

# Latency classes (§10) — informative enum for manifests
LATENCY_CLASSES: frozenset[str] = frozenset({"REALTIME_P2P", "ASYNC_BATCH"})

DEFAULT_VARIANCE_THRESHOLD = 0.05


def c1_safe(value: Any) -> Any:
    """NovaPanda C1 canonical JSON forbids float — encode as decimal strings."""
    if isinstance(value, float):
        return format(value, ".6g")
    if isinstance(value, dict):
        return {str(k): c1_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [c1_safe(v) for v in value]
    if isinstance(value, tuple):
        return [c1_safe(v) for v in value]
    return value


def _as_float(value: Any) -> Optional[float]:
    if value is None or value == "UNKNOWN":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def compare_evidence(
    provider: dict[str, Any],
    consumer: dict[str, Any],
    *,
    metric_key: str = "kwh_delivered",
    threshold: float = DEFAULT_VARIANCE_THRESHOLD,
) -> dict[str, Any]:
    """Local dual-sided metric compare — does **not** mutate Exchange state.

    Caller may use ``variance_exceeded`` to decide whether to invoke CORE
    ``dispute()`` after VERIFIED. Adapters MUST NOT invent a DISPUTE state.
    """
    p = _as_float(provider.get(metric_key))
    c = _as_float(consumer.get(metric_key))
    report: dict[str, Any] = {
        "metric_key": metric_key,
        "provider_value": provider.get(metric_key),
        "consumer_value": consumer.get(metric_key),
        "variance_threshold": threshold,
        "variance": None,
        "variance_exceeded": False,
        "comparable": False,
    }
    if p is None or c is None:
        report["reason"] = "missing_or_non_numeric"
        return report
    denom = max(abs(p), abs(c), 1e-12)
    variance = abs(p - c) / denom
    report["comparable"] = True
    report["variance"] = variance
    report["variance_exceeded"] = variance > threshold
    return report


def normalize_min_telemetry(
    raw: dict[str, Any],
    *,
    required: Iterable[str] = MIN_TELEMETRY_KEYS,
) -> dict[str, Any]:
    """Graceful degrade: fill UNKNOWN for missing MVP keys; never raise.

    Maps ``device_state`` → ``task_status`` when the latter is absent.
    Appends ``API_DEPRECATED_WARNING`` to ``warnings`` when any key was filled.
    """
    out = dict(raw)
    if "task_status" not in out and out.get("device_state") is not None:
        out["task_status"] = out["device_state"]
    warnings: list[Any] = list(out.get("warnings") or [])
    degraded = False
    for key in required:
        if key not in out or out[key] is None or out[key] == "":
            out[key] = "UNKNOWN"
            degraded = True
    if degraded and API_DEPRECATED_WARNING not in warnings:
        warnings.append(API_DEPRECATED_WARNING)
    if warnings:
        out["warnings"] = warnings
    return out


class EmbodiedBodyAdapter(ABC):
    """身体总线：遥测 / 物理完成 / deliverable 规范化 / 可选下发指令。

    MUST NOT sign VDC or write Exchange state.

    ``dispatch_command`` is an **Intent Suggestion** only; chassis hardware
    safety loops retain veto power (PHYSICAL_SAFETY_INTERRUPT ≠ protocol breach).
    """

    @abstractmethod
    def extract_telemetry(self) -> dict[str, Any]:
        """Read physical metrics (battery, pose, velocity, …)."""

    @abstractmethod
    def await_physical_completion(
        self,
        task_id: str,
        timeout: float = 30.0,
    ) -> dict[str, Any]:
        """Block until physical task completes; return raw evidence."""

    @abstractmethod
    def to_deliverable(self, evidence: dict[str, Any]) -> dict[str, Any]:
        """Map evidence → canonical JSON for result_hash / Schema·PHYS verify."""

    def dispatch_command(self, intent: dict[str, Any]) -> dict[str, Any]:
        """Intent Suggestion → body. Chassis safety may refuse (not a protocol breach)."""
        raise NotImplementedError(
            f"{type(self).__name__} does not implement dispatch_command"
        )

    def compare_evidence(
        self,
        provider: dict[str, Any],
        consumer: dict[str, Any],
        *,
        metric_key: str = "kwh_delivered",
        threshold: Optional[float] = None,
    ) -> dict[str, Any]:
        """Optional helper; default uses module-level compare_evidence."""
        thr = (
            DEFAULT_VARIANCE_THRESHOLD if threshold is None else float(threshold)
        )
        return compare_evidence(
            provider, consumer, metric_key=metric_key, threshold=thr
        )
