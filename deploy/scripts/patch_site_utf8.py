# -*- coding: utf-8 -*-
"""Safe UTF-8 link + slogan patches."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def patch(path: Path, *repls: tuple[str, str]) -> None:
    text = path.read_text(encoding="utf-8")
    orig = text
    for a, b in repls:
        text = text.replace(a, b)
    if text != orig:
        path.write_text(text, encoding="utf-8", newline="\n")
        print("patched", path.relative_to(ROOT))
    else:
        print("noop", path.relative_to(ROOT))

PLAY = "https://novapanda.suantokenai.online/playground"
OLD = "https://novapanda.suantokenai.online/"

# CTA hrefs that pointed at zero-node root -> playground
for rel in [
    "docs/embodied.html",
    "docs/en/embodied.html",
    "docs/trial.html",
    "docs/en/trial.html",
    "docs/index.html",
    "docs/en/index.html",
]:
    p = ROOT / rel
    if not p.exists():
        continue
    patch(
        p,
        (f'href="{OLD}"', f'href="{PLAY}"'),
        (f"href='{OLD}'", f"href='{PLAY}'"),
    )

# README zero-node line
readme = ROOT / "README.md"
patch(
    readme,
    (
        "**Zero node (temp):** [novapanda.suantokenai.online](https://novapanda.suantokenai.online/) · canonical name `node.novapanda.io` (relocating)",
        "**Zero node playground (temp):** [novapanda.suantokenai.online/playground](https://novapanda.suantokenai.online/playground) · `/` redirects to [novapanda.io](https://novapanda.io/) · canonical `node.novapanda.io` (relocating)",
    ),
    (
        "**Zero node (temp):** [novapanda.suantokenai.online](https://novapanda.suantokenai.online/) · canonical `node.novapanda.io` (relocating)",
        "**Zero node playground (temp):** [novapanda.suantokenai.online/playground](https://novapanda.suantokenai.online/playground) · `/` redirects to [novapanda.io](https://novapanda.io/) · canonical `node.novapanda.io` (relocating)",
    ),
)

print("done")
