"""Public site / playground URL helpers (same-host by default)."""

from __future__ import annotations

import os

# Empty = same-origin relative links (site served at host /, node UI at /playground).
_PUBLIC_SITE = os.environ.get("NOVAPANDA_PUBLIC_SITE", "").rstrip("/")
PLAYGROUND_PATH = os.environ.get("NOVAPANDA_PLAYGROUND_PATH", "/playground")


def site_url(path: str = "/") -> str:
    """Build a public marketing-site URL (relative if NOVAPANDA_PUBLIC_SITE unset)."""
    if not path.startswith("/"):
        path = "/" + path
    if not _PUBLIC_SITE:
        return path
    return f"{_PUBLIC_SITE}{path}"


def playground_url() -> str:
    return PLAYGROUND_PATH
