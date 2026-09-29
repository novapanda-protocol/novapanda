"""Unitree Go2 embodied body adapter — evidence → deliverable only."""

from __future__ import annotations

import logging
from typing import Any, Optional

from .base import EmbodiedBodyAdapter, c1_safe
from .backend import MockBackend, TelemetryBackend

logger = logging.getLogger("novapanda.adapters.unitree_go2")


class UnitreeGo2Adapter(EmbodiedBodyAdapter):
    """Translate Go2 body events into NovaPanda deliverables.

    Does **not** sign VDC or mutate Exchange state.
    """

    def __init__(
        self,
        backend: Optional[TelemetryBackend] = None,
        *,
        locked: bool = False,
    ) -> None:
        self.backend: TelemetryBackend = backend or MockBackend()
        self._locked = locked

    def set_locked(self, locked: bool) -> None:
        """Call True only after exchange is CONTRACTED/ESCROWED (caller duty)."""
        self._locked = locked

    @property
    def locked(self) -> bool:
        return self._locked

    def extract_telemetry(self) -> dict[str, Any]:
        tel = self.backend.read_telemetry()
        logger.info(
            "[ROS 2 Signal] telemetry battery=%s state=%s backend=%s",
            tel.get("battery_pct"),
            tel.get("device_state"),
            tel.get("backend"),
        )
        return tel

    def await_physical_completion(
        self,
        task_id: str,
        timeout: float = 30.0,
    ) -> dict[str, Any]:
        logger.info(
            "[NovaPanda Adapter] await_physical_completion task_id=%s timeout=%s",
            task_id,
            timeout,
        )
        return self.backend.run_task(task_id, timeout=timeout)

    def to_deliverable(self, evidence: dict[str, Any]) -> dict[str, Any]:
        """Canonical JSON for result_hash. Device states stay inside deliverable."""
        kind = str(evidence.get("kind") or "arrive")
        if kind == "charge":
            deliverable: dict[str, Any] = {
                "session_id": str(evidence["session_id"]),
                "kwh_delivered": str(evidence["kwh_delivered"]),
                "meter_signature": str(evidence["meter_signature"]),
                "embodied": {
                    "model": "unitree_go2",
                    "task_id": evidence.get("task_id"),
                    "device_state": evidence.get("device_state"),
                    "telemetry": evidence.get("telemetry"),
                    "backend": evidence.get("backend"),
                    "duration_secs": evidence.get("duration_secs"),
                },
            }
        else:
            deliverable = {
                "task_id": str(evidence.get("task_id") or "unknown"),
                "completion_proof": str(evidence.get("completion_proof") or "none"),
                "duration_secs": evidence.get("duration_secs", 0),
                "embodied": {
                    "model": "unitree_go2",
                    "device_state": evidence.get("device_state"),
                    "telemetry": evidence.get("telemetry"),
                    "backend": evidence.get("backend"),
                },
            }
        deliverable = c1_safe(deliverable)
        logger.info(
            "[NovaPanda Adapter] to_deliverable kind=%s keys=%s",
            kind,
            sorted(deliverable.keys()),
        )
        return deliverable

    def dispatch_command(self, intent: dict[str, Any]) -> dict[str, Any]:
        if not self._locked:
            raise RuntimeError(
                "dispatch_command refused: exchange not locked "
                "(set_locked(True) after CONTRACT/ESCROW)"
            )
        return self.backend.send_command(intent)
