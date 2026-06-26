"""Regenerate entity CSVs from harvest + curated ladder (no Tavily re-run)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from agents import enrichment  # noqa: E402
from config import CSV_PATH, PROMETHEUX_CSV_NAME, ROOT as PROJECT_ROOT  # noqa: E402


def main() -> int:
    hits = enrichment.load_harvest()
    rows = enrichment.build_expanded_csv_rows(hits)
    n = enrichment.write_entities_csv(rows, CSV_PATH)
    enrichment.write_entities_csv(rows, PROJECT_ROOT / "data" / "ergenverse_entities.csv")

    upload_dir = PROJECT_ROOT / "data" / "upload_to_prometheux"
    upload_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CSV_PATH, upload_dir / PROMETHEUX_CSV_NAME)

    print(f"Wrote {n} rows → {CSV_PATH}")
    print(f"  Chinese: {sum(1 for r in rows if r['Language'] == 'zh')}")
    print(f"  Copied → {upload_dir / PROMETHEUX_CSV_NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
