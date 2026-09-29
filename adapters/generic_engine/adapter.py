"""Configuration-driven embodied adapter — one engine, many manifests."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Optional, Union

from novapanda.ecosystem.registry import ADAPTERS_DIR, load_adapter

from .base import (
    DEFAULT_VARIANCE_THRESHOLD,
    PHYSICAL_SAFETY_INTERRUPT,
    EmbodiedBodyAdapter,
    c1_safe,
    compare_evidence,
    normalize_min_telemetry,
)
from .backend import MockManifestBackend

logger = logging.getLogger("novapanda.adapters.generic_engine")

PathLike = Union[str, Path]


class GenericEmbodiedAdapter(EmbodiedBodyAdapter):
    """Read ``adapters/<slug>/manifest.json`` → Mock deliverables.

    Does **not** sign VDC or mutate Exchange state.
    Real bus backends (ROS2 / MQTT) are out of scope for this phase.
    """

    def __init__(
        self,
        manifest: dict[str, Any],
        *,
        backend: Optional[MockManifestBackend] = None,
        locked: bool = False,
    ) -> None:
        self.manifest = dict(manifest)
        self.slug = str(manifest.get("slug") or "unknown")
        self.bus_type = str(manifest.get("bus_type") or "MOCK")
        self.profile = str(
            manifest.get("deliverable_profile") or "actuation.robot.task"
        )
        raw_thr = manifest.get("variance_threshold", DEFAULT_VARIANCE_THRESHOLD)
        try:
            self.variance_threshold = float(raw_thr)
        except (TypeError, ValueError):
            self.variance_threshold = DEFAULT_VARIANCE_THRESHOLD
        self._locked = locked
        self.backend = backend or MockManifestBackend(
            manifest.get("mock_default") or {},
            bus_type=self.bus_type,
            slug=self.slug,
        )

    @classmethod
    def from_slug(cls, slug: str, *, locked: bool = False) -> "GenericEmbodiedAdapter":
        m = load_adapter(slug)
        raw = m.raw or {}
        return cls(raw, locked=locked)

    @classmethod
    def from_manifest_path(
        cls, path: PathLike, *, locked: bool = False
    ) -> "GenericEmbodiedAdapter":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(data, locked=locked)

    def set_locked(self, locked: bool) -> None:
        self._locked = locked

    @property
    def locked(self) -> bool:
        return self._locked

    def extract_telemetry(self) -> dict[str, Any]:
        tel = normalize_min_telemetry(self.backend.read_telemetry())
        logger.info(
            "[Generic Engine] telemetry slug=%s bus=%s state=%s warnings=%s",
            self.slug,
            self.bus_type,
            tel.get("task_status") or tel.get("device_state"),
            tel.get("warnings"),
        )
        return tel

    def await_physical_completion(
        self,
        task_id: str,
        timeout: float = 30.0,
    ) -> dict[str, Any]:
        logger.info(
            "[Generic Engine] await_physical_completion slug=%s task_id=%s",
            self.slug,
            task_id,
        )
        return self.backend.run_task(task_id, timeout=timeout)

    def to_deliverable(self, evidence: dict[str, Any]) -> dict[str, Any]:
        kind = str(evidence.get("kind") or "arrive")
        use_energy = self.profile == "energy.electric.dc" or kind == "charge"
        embodied: dict[str, Any] = {
            "slug": self.slug,
            "bus_type": self.bus_type,
            "task_id": evidence.get("task_id"),
            "device_state": evidence.get("device_state"),
            "telemetry": evidence.get("telemetry"),
            "backend": evidence.get("backend"),
            "status": self.manifest.get("status"),
        }
        if evidence.get("interrupt_reason") == PHYSICAL_SAFETY_INTERRUPT or (
            kind == PHYSICAL_SAFETY_INTERRUPT
        ):
            embodied["interrupt_reason"] = PHYSICAL_SAFETY_INTERRUPT
            embodied["protocol_breach"] = False

        if use_energy and kind != PHYSICAL_SAFETY_INTERRUPT:
            deliverable: dict[str, Any] = {
                "session_id": str(evidence.get("session_id") or f"sess-{self.slug}"),
                "kwh_delivered": str(evidence.get("kwh_delivered") or "0"),
                "meter_signature": str(
                    evidence.get("meter_signature") or f"mock-meter-{self.slug}"
                ),
                "embodied": embodied,
            }
        else:
            deliverable = {
                "task_id": str(evidence.get("task_id") or "unknown"),
                "completion_proof": str(
                    evidence.get("completion_proof") or f"mock-{self.slug}"
                ),
                "duration_secs": evidence.get("duration_secs", 0),
                "embodied": embodied,
            }

        # Dual-sided optional fields — annotate only; never dispute here.
        counter = evidence.get("counterparty_evidence")
        if isinstance(counter, dict):
            deliverable["counterparty_evidence"] = counter
            metric = "kwh_delivered" if use_energy else "duration_secs"
            provider_slice = {
                metric: deliverable.get(metric) or evidence.get(metric),
            }
            report = compare_evidence(
                provider_slice,
                counter,
                metric_key=metric,
                threshold=self.variance_threshold,
            )
            deliverable["variance_threshold"] = self.variance_threshold
            deliverable["variance"] = report.get("variance")
            deliverable["variance_exceeded"] = report.get("variance_exceeded")

        if evidence.get("interrupt_reason") == PHYSICAL_SAFETY_INTERRUPT:
            deliverable["interrupt_reason"] = PHYSICAL_SAFETY_INTERRUPT
            deliverable["protocol_breach"] = False

        deliverable = c1_safe(deliverable)
        logger.info(
            "[Generic Engine] to_deliverable slug=%s profile=%s keys=%s",
            self.slug,
            self.profile,
            sorted(deliverable.keys()),
        )
        return deliverable

    def dispatch_command(self, intent: dict[str, Any]) -> dict[str, Any]:
        """Intent Suggestion only; requires exchange locked (caller duty)."""
        if not self._locked:
            raise RuntimeError(
                "dispatch_command refused: exchange not locked "
                "(set_locked(True) after CONTRACT/ESCROW)"
            )
        return self.backend.send_command(intent)


def list_embodied_slugs(*, adapters_dir: Optional[Path] = None) -> list[str]:
    """Slugs that declare bus_type or kind=robot_bus (excluding _* dirs)."""
    root = Path(adapters_dir or ADAPTERS_DIR)
    out: list[str] = []
    for path in sorted(root.glob("*/manifest.json")):
        if path.parent.name.startswith("_"):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("bus_type") or data.get("kind") == "robot_bus":
            out.append(str(data["slug"]))
    return out
