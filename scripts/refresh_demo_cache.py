"""Regenerate data/demo_cache.json via full pipeline (Tavily + Senso + Prometheux)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from orchestrator import save_demo_cache  # noqa: E402


def main() -> int:
    print("Running full pipeline for demo cache...")
    data = save_demo_cache()
    inv = data["investigation"]
    print(f"  engine={inv.get('engine')}")
    print(f"  naming={len(inv.get('naming_conflicts', []))}")
    print(f"  cross_novel={len(inv.get('cross_novel_references', []))}")
    print(f"  → {ROOT / 'data' / 'demo_cache.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
