"""
Refresh Senso KB with embedded text (not hyperlinks).

Senso cannot fetch URLs — every fact must be in the document body.
This script ingests:
  - All CSV rows as individual fact documents
  - Cross-novel encounter corpus
  - Tavily harvest snippets (if latest_harvest.json exists)
"""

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
    print("Refreshing Senso Ergenverse folder (embedded text only)...")
    summary = canon_keeper.refresh_senso_kb(include_harvest=True)
    print(summary)

    print("\nTest query:")
    r = canon_keeper.query(
        "What cultivation step is 踏天 for Wang Lin, and how does Meng Hao relate to Luo Tian?"
    )
    print((r.get("answer") or "")[:400])
    print(f"\nRetrieved {len(r.get('results', []))} chunks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
