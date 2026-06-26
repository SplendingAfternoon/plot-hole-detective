"""Bulk ingest into Senso — full embedded-text refresh (same as senso_refresh.py)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from agents import canon_keeper  # noqa: E402


def main() -> int:
    print("Full Senso refresh (CSV + encounters + local md + extract + harvest)...")
    summary = canon_keeper.refresh_senso_kb(
        include_harvest=True,
        include_local_md=True,
        include_extract=True,
    )
    print(summary)
    canon_keeper.ensure_step4_multi_source_rows()
    print("\nStep 4 multi-source canon rows OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
