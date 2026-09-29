"""Config-driven embodied engine — see ``adapters/EMBODIED.md``."""

from .adapter import GenericEmbodiedAdapter, list_embodied_slugs
from .base import (
    API_DEPRECATED_WARNING,
    DEFAULT_VARIANCE_THRESHOLD,
    LATENCY_CLASSES,
    MIN_TELEMETRY_KEYS,
    PHYSICAL_SAFETY_INTERRUPT,
    EmbodiedBodyAdapter,
    c1_safe,
    compare_evidence,
    normalize_min_telemetry,
)
from .backend import MockManifestBackend
from .plugin import build_deliverable

__all__ = [
    "API_DEPRECATED_WARNING",
    "DEFAULT_VARIANCE_THRESHOLD",
    "EmbodiedBodyAdapter",
    "GenericEmbodiedAdapter",
    "LATENCY_CLASSES",
    "MIN_TELEMETRY_KEYS",
    "MockManifestBackend",
    "PHYSICAL_SAFETY_INTERRUPT",
    "build_deliverable",
    "c1_safe",
    "compare_evidence",
    "list_embodied_slugs",
    "normalize_min_telemetry",
]
