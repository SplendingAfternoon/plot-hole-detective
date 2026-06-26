"""Best-effort upload of ergenverse_entities.csv to Prometheux cloud disk."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from agents import detective  # noqa: E402


def main() -> int:
    print("Uploading CSV to Prometheux...")
    result = detective.upload_csv_to_prometheux()
    print(json.dumps(result, ensure_ascii=False, indent=2)[:2000])

    inv = detective.investigate()
    print(
        f"\nEngine: {inv.get('engine')} | "
        f"naming={len(inv.get('naming_conflicts', []))} "
        f"timeline_order={len(inv.get('timeline_order_clashes', []))}"
    )
    if inv.get("engine") != "prometheux":
        print("\nCloud CSV may need UI upload — run_concept fell back to local CSV.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
