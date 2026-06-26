"""
ONE-SHOT DATA ENRICHMENT — run this first.

What it does:
  1. Tavily: runs 17 Chinese-priority search queries, saves full text snippets
  2. Senso: ingests EMBEDDED content (Senso cannot read hyperlinks)
  3. CSV: builds ~29-row ergenverse_entities_2.csv for Prometheux project 261e793f6cb
  4. Encounters: re-ingests cross-novel timeline docs into Senso

After this, run:
  python scripts/sync_prometheux_csv.py   # push CSV to Prometheux cloud
  streamlit run app.py                    # demo UI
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

from agents import canon_keeper, enrichment  # noqa: E402
from config import CSV_PATH, ROOT  # noqa: E402


def main() -> int:
    print("=" * 60)
    print("STEP 1/4 — Tavily harvest (Chinese-priority searches)")
    print("=" * 60)
    hits = enrichment.harvest_searches(max_results=5)
    valid = [h for h in hits if h.get("content")]
    path = enrichment.save_harvest(hits)
    print(f"  Saved {len(valid)} hits with embedded text → {path}")
    zh = sum(1 for h in valid if h.get("priority") == "zh")
    print(f"  Chinese-priority domains: {zh}/{len(valid)}")

    print("\n" + "=" * 60)
    print("STEP 2/4 — Build expanded CSV (ergenverse_entities_2.csv)")
    print("=" * 60)
    rows = enrichment.build_expanded_csv_rows(valid)
    n = enrichment.write_entities_csv(rows, CSV_PATH)
    # Mirror for local tools still pointing at v1 filename
    enrichment.write_entities_csv(rows, ROOT / "data" / "ergenverse_entities.csv")
    print(f"  Wrote {n} rows → {CSV_PATH}")
    print(f"  Chinese rows: {sum(1 for r in rows if r['Language'] == 'zh')}")

    print("\n" + "=" * 60)
    print("STEP 3/4 — Senso ingest (embedded CSV rows + harvest text)")
    print("=" * 60)
    senso = canon_keeper.refresh_senso_kb(include_harvest=True)
    print(f"  Senso refresh: {senso}")

    print("\n" + "=" * 60)
    print("STEP 4/4 — Verify Senso can answer from embedded content")
    print("=" * 60)
    test = canon_keeper.query(
        "What is Wang Lin fourth step realm in Renegade Immortal? Cite embedded sources only."
    )
    print(f"  Sample answer: {(test.get('answer') or '')[:280]}...")

    print("\n" + "=" * 60)
    print("DONE. Next: python scripts/sync_prometheux_csv.py")
    print("Then upload data/upload_to_prometheux/ergenverse_entities_2.csv in Prometheux UI/chat.")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
