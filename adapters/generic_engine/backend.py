"""Manifest-driven mock backend for embodied skeletons."""

from __future__ import annotations

import time
from typing import Any, Optional

from .base import PHYSICAL_SAFETY_INTERRUPT


class MockManifestBackend:
    """Deterministic mock: no ROS / MQTT / cloud calls.

    ``mock_default`` from manifest.json seeds telemetry and completion evidence.
    Set ``force_safety_interrupt=True`` to simulate chassis veto.
    """

    def __init__(
        self,
        mock_default: Optional[dict[str, Any]] = None,
        *,
        bus_type: str = "MOCK",
        slug: str = "generic",
        force_safety_interrupt: bool = False,
    ) -> None:
        seed = dict(mock_default or {})
        self.bus_type = bus_type
        self.slug = slug
        self.force_safety_interrupt = force_safety_interrupt
        self._telemetry = dict(seed.get("telemetry") or {})
        if "battery_pct" not in self._telemetry:
            self._telemetry["battery_pct"] = 80.0
        if "device_state" not in self._telemetry:
            self._telemetry["device_state"] = "IDLE"
        self._completion = dict(seed.get("completion") or {})
        self._duration = float(seed.get("duration_secs", 0.05))

    def read_telemetry(self) -> dict[str, Any]:
        out = dict(self._telemetry)
        out["backend"] = "mock"
        out["bus_type"] = self.bus_type
        out["slug"] = self.slug
        return out

    def run_task(self, task_id: str, timeout: float = 30.0) -> dict[str, Any]:
        _ = timeout
        time.sleep(min(self._duration, 0.2))
        if self.force_safety_interrupt:
            self._telemetry["device_state"] = "ESTOP"
            tel = self.read_telemetry()
            return {
                "task_id": task_id,
                "kind": PHYSICAL_SAFETY_INTERRUPT,
                "interrupt_reason": PHYSICAL_SAFETY_INTERRUPT,
                "protocol_breach": False,
                "completion_proof": f"safety-interrupt-{self.slug}-{task_id}",
                "duration_secs": self._duration,
                "device_state": "ESTOP",
                "telemetry": tel,
                "backend": "mock",
                "bus_type": self.bus_type,
                "slug": self.slug,
            }
        tel = self.read_telemetry()
        tel["device_state"] = "TASK_DONE"
        self._telemetry["device_state"] = "TASK_DONE"
        evidence: dict[str, Any] = {
            "task_id": task_id,
            "kind": self._completion.get("kind") or "arrive",
            "completion_proof": self._completion.get("completion_proof")
            or f"mock-{self.slug}-{task_id}",
            "duration_secs": self._duration,
            "device_state": "TASK_DONE",
            "telemetry": tel,
            "backend": "mock",
            "bus_type": self.bus_type,
            "slug": self.slug,
        }
        for key in ("session_id", "kwh_delivered", "meter_signature"):
            if key in self._completion:
                evidence[key] = self._completion[key]
        if evidence["kind"] == "charge":
            evidence.setdefault("session_id", f"sess-{task_id}")
            evidence.setdefault("kwh_delivered", "1.5")
            evidence.setdefault("meter_signature", f"mock-meter-{self.slug}")
        return evidence

    def send_command(self, intent: dict[str, Any]) -> dict[str, Any]:
        """Intent Suggestion only — chassis may refuse via force_safety_interrupt."""
        if self.force_safety_interrupt:
            return {
                "accepted": False,
                "intent_suggestion": True,
                "interrupt_reason": PHYSICAL_SAFETY_INTERRUPT,
                "protocol_breach": False,
                "backend": "mock",
                "bus_type": self.bus_type,
                "slug": self.slug,
                "intent": intent,
            }
        self._telemetry["device_state"] = "MOVING"
        return {
            "accepted": True,
            "intent_suggestion": True,
            "backend": "mock",
            "bus_type": self.bus_type,
            "slug": self.slug,
            "intent": intent,
        }
