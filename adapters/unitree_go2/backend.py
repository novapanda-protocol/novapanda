"""Telemetry backends: Mock (default) + optional ROS 2 (soft import)."""

from __future__ import annotations

import hashlib
import logging
import time
from dataclasses import dataclass, field
from typing import Any, Optional, Protocol

logger = logging.getLogger("novapanda.adapters.unitree_go2")


def _meter_signature(session_id: str, kwh: str) -> str:
    raw = f"{session_id}|{kwh}|unitree_go2_mock".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class TelemetryBackend(Protocol):
    def read_telemetry(self) -> dict[str, Any]: ...

    def run_task(self, task_id: str, *, timeout: float) -> dict[str, Any]: ...

    def send_command(self, intent: dict[str, Any]) -> dict[str, Any]: ...


@dataclass
class MockBackend:
    """In-process fake Go2 — no ROS, CI-safe."""

    battery_pct: float = 18.0
    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    device_state: str = "idle"
    _tasks: dict[str, dict[str, Any]] = field(default_factory=dict)

    def read_telemetry(self) -> dict[str, Any]:
        return {
            "model": "unitree_go2",
            "battery_pct": self.battery_pct,
            "pose": {"x": self.x, "y": self.y, "yaw": 0.0},
            "velocity": {"vx": self.vx, "vy": 0.0},
            "device_state": self.device_state,
            "backend": "mock",
        }

    def run_task(self, task_id: str, *, timeout: float) -> dict[str, Any]:
        # timeout reserved for API parity with real backends
        _ = timeout
        kind = "charge" if "charge" in task_id.lower() else "arrive"
        t0 = time.time()
        if kind == "charge":
            self.device_state = "charging"
            logger.info("[ROS 2 Signal] mock battery ramp (no rclpy)")
            self.battery_pct = min(100.0, max(self.battery_pct, 85.0))
            self.device_state = "idle"
            session_id = f"go2-chg-{task_id}"
            kwh = "1.250"
            evidence = {
                "task_id": task_id,
                "kind": "charge",
                "session_id": session_id,
                "kwh_delivered": kwh,
                "meter_signature": _meter_signature(session_id, kwh),
                "device_state": "charging_complete",
                "telemetry": self.read_telemetry(),
                "duration_secs": round(time.time() - t0, 3),
                "backend": "mock",
            }
        else:
            self.device_state = "moving"
            logger.info("[ROS 2 Signal] mock odom goal reached (no rclpy)")
            self.x, self.y = 2.0, 1.0
            self.vx = 0.0
            self.device_state = "arrived"
            evidence = {
                "task_id": task_id,
                "kind": "arrive",
                "completion_proof": f"pose:{self.x:.2f},{self.y:.2f}",
                "duration_secs": round(time.time() - t0, 3),
                "device_state": "arrived",
                "telemetry": self.read_telemetry(),
                "backend": "mock",
            }
            self.device_state = "idle"
        self._tasks[task_id] = evidence
        logger.info("[NovaPanda Adapter] physical evidence ready task_id=%s kind=%s", task_id, kind)
        return evidence

    def send_command(self, intent: dict[str, Any]) -> dict[str, Any]:
        action = str(intent.get("action") or intent.get("command") or "noop")
        logger.info("[NovaPanda Adapter] dispatch_command action=%s (mock)", action)
        if action in ("stand_up", "sit", "move", "dock_charge", "navigate"):
            self.device_state = "busy"
            # Instant mock ack; await_physical_completion owns completion evidence.
            self.device_state = "idle"
            return {"ok": True, "action": action, "backend": "mock"}
        return {"ok": False, "action": action, "error": "unknown_action", "backend": "mock"}


class Ros2Backend:
    """Optional ROS 2 body. Soft-imports rclpy; not used in default CI."""

    def __init__(
        self,
        *,
        battery_topic: str = "/battery_state",
        odom_topic: str = "/odom",
        node_name: str = "novapanda_unitree_go2",
    ) -> None:
        try:
            import rclpy  # type: ignore
            from rclpy.node import Node  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise ImportError(
                "rclpy not available. Source a ROS 2 distro or use MockBackend. "
                "See adapters/unitree_go2/README.md"
            ) from exc
        self._rclpy = rclpy
        if not rclpy.ok():
            rclpy.init()
        self._node: Any = Node(node_name)
        self._battery_topic = battery_topic
        self._odom_topic = odom_topic
        self._last_battery: Optional[float] = None
        self._last_pose: dict[str, float] = {"x": 0.0, "y": 0.0, "yaw": 0.0}
        # Subscriptions are placeholders — real QoS/msg types depend on Unitree stack.
        logger.warning(
            "Ros2Backend constructed; wire Unitree msg types before production use "
            "(topics=%s, %s)",
            battery_topic,
            odom_topic,
        )

    def read_telemetry(self) -> dict[str, Any]:
        return {
            "model": "unitree_go2",
            "battery_pct": self._last_battery,
            "pose": dict(self._last_pose),
            "velocity": {"vx": None, "vy": None},
            "device_state": "unknown",
            "backend": "ros2",
            "topics": {
                "battery": self._battery_topic,
                "odom": self._odom_topic,
            },
        }

    def run_task(self, task_id: str, *, timeout: float) -> dict[str, Any]:
        raise NotImplementedError(
            "Ros2Backend.run_task requires a hardware partner integration; "
            f"use MockBackend for CI (task_id={task_id}, timeout={timeout})"
        )

    def send_command(self, intent: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError(
            f"Ros2Backend.send_command not wired for intent={intent!r}"
        )

    def shutdown(self) -> None:
        try:
            self._node.destroy_node()
        finally:
            if self._rclpy.ok():
                self._rclpy.shutdown()
