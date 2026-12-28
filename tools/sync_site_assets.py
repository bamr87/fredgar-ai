#!/usr/bin/env python3
"""Copy the app's stylesheet and favicon into the static mirror.

``frontend/src/index.css`` is the one design system. The mirror renders from
``src/`` alone (the Docker image has no ``frontend/``), so it carries a copy.

    python3 tools/sync_site_assets.py --write   # refresh the copies
    python3 tools/sync_site_assets.py --check   # exit 1 when a copy is stale
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src/warehouse/templates/staticsite/assets"
COPIES = {
    ROOT / "frontend/src/index.css": ASSETS / "app.css",
    ROOT / "frontend/public/favicon.svg": ASSETS / "favicon.svg",
}


def stale() -> list[Path]:
    return [
        dst
        for src, dst in COPIES.items()
        if not dst.exists() or dst.read_bytes() != src.read_bytes()
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="refresh the copies")
    mode.add_argument("--check", action="store_true", help="exit 1 when a copy is stale")
    args = parser.parse_args()
    outdated = stale()
    if args.write:
        for src, dst in COPIES.items():
            dst.write_bytes(src.read_bytes())
    for dst in outdated:
        print(f"{'updated' if args.write else 'stale'}: {dst.relative_to(ROOT)}")
    return 1 if args.check and outdated else 0


if __name__ == "__main__":
    sys.exit(main())
