"""Prepare ergenverse_entities_2.csv for manual Prometheux upload."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from agents import detective  # noqa: E402
from config import CSV_PATH, PROMETHEUX_CSV_NAME, PROMETHEUX_PROJECT_ID  # noqa: E402


def main() -> int:
    upload_dir = ROOT / "data" / "upload_to_prometheux"
    upload_dir.mkdir(parents=True, exist_ok=True)
    dest = upload_dir / PROMETHEUX_CSV_NAME
    shutil.copy2(CSV_PATH, dest)

    rows = CSV_PATH.read_text(encoding="utf-8").count("\n") - 1
    abs_path = dest.resolve()

    print("=" * 60)
    print("PROMETHEUX UPLOAD GUIDE")
    print("=" * 60)
    print()
    print("FILE TO UPLOAD TO PROMETHEUX (use this exact path):")
    print(f"  {abs_path}")
    print()
    print("  (Same bytes as data/ergenverse_entities_2.csv — upload copy is for convenience.)")
    print()
    print("WHY:")
    print("  Prometheux cloud concepts are bound to:")
    print(f"    disk/project_{PROMETHEUX_PROJECT_ID}/{PROMETHEUX_CSV_NAME}")
    print(f"  ({rows} rows — Chinese cultivation + cross-novel lore)")
    print()
    print("HOW TO UPLOAD:")
    print("  1. Open Prometheux project 261e793f6cb")
    print("  2. Data / disk → upload or replace ergenverse_entities_2.csv")
    print("     OR drop the file into the Prometheux assistant chat")
    print("  3. Concepts rerun automatically (naming, cross_source, etc.)")
    print()
    print("ABOUT THE 'API upload failed' MESSAGE:")
    print("  This is EXPECTED. Prometheux's connect_sources API returns")
    print("  HTTP 500/400 for disk CSV uploads — it is not a bug in your file.")
    print("  Manual UI/chat upload is the supported path.")
    print()
    print("=" * 60)

    api_ok = False
    try:
        detective.upload_csv_to_prometheux()
        api_ok = True
        print("API upload succeeded (unexpected — you're done).")
    except Exception as exc:
        print(f"API upload skipped (expected): {exc.__class__.__name__}")

    inv = detective.investigate()
    print(
        f"\nLocal Detective check: engine={inv.get('engine')} "
        f"naming={len(inv.get('naming_conflicts', []))} "
        f"cross_source={len(inv.get('cross_source_conflicts', []))}"
    )
    if not api_ok:
        print("\n→ Upload the file above to Prometheux, then rerun this script to verify cloud counts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
