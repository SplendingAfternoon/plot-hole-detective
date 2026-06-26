"""Print a rehearsal walkthrough for the Devpost demo."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from orchestrator import load_demo_cache  # noqa: E402


def main() -> int:
    data = load_demo_cache()
    inv = data["investigation"]
    print("=" * 60)
    print("PLOT HOLE DETECTIVE — DEMO REHEARSAL")
    print("=" * 60)
    print()
    print("QUERY:", data.get("query"))
    print()
    print("VERDICT:", data.get("summary"))
    print()
    print("CANONKEEPER (excerpt):")
    answer = data.get("agents", {}).get("canon_keeper", {}).get("answer", "")
    print(answer[:500])
    if len(answer) > 500:
        print("...")
    print()
    print("METRICS:")
    print(f"  naming_conflicts: {len(inv.get('naming_conflicts', []))}")
    print(f"  timeline_order_clashes: {len(inv.get('timeline_order_clashes', []))}")
    print(f"  engine:           {inv.get('engine')}")
    print()
    print("STEP 4 NAMING (say aloud):")
    for c in inv.get("naming_conflicts", []):
        print(
            f"  - {c['novel_en_1']} ({c['realm_en_1']}) "
            f"vs {c['novel_en_2']} ({c['realm_en_2']})"
        )
    print()
    print()
    print("Full script: docs/VIDEO_SCRIPT.md")
    print("Streamlit:   streamlit run app.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
