"""Audit CSV + encounters for empty fields, schema violations, bad URLs."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from config import CSV_PATH, ENCOUNTERS_CSV_PATH, SOURCE_URLS  # noqa: E402
from agents.detective import load_rows, reason_entities  # noqa: E402

REQUIRED = ("Novel_en", "Novel_cn", "Protagonist", "Realm_en", "Realm_cn", "Source_url")
CANON_BAIKE = "https://baike.baidu.com/item/%E4%B8%80%E5%BF%B5%E6%B0%B8%E6%81%92/19615722"
CANON_BILI = "https://www.bilibili.com/read/cv9418987"
CANON_TOUTIAO = "https://www.toutiao.com/article/7614482931377111579/"
SIDE_ENTITY_MARKERS = ("(avatar)", "(bead)", "(bottle)", "Mie Sheng Elder", "Luo Mo")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    rows = load_rows()
    print(f"CSV rows: {len(rows)}")

    for i, r in enumerate(rows, start=2):
        for f in REQUIRED:
            if not str(r.get(f, "")).strip():
                errors.append(f"line {i}: empty {f}")
        if r["Realm_en"] == r["Protagonist"] and r["Protagonist"] not in ("Luo Tian",):
            errors.append(f"line {i}: Realm_en equals Protagonist ({r['Protagonist']})")
        for m in SIDE_ENTITY_MARKERS:
            if m in r["Protagonist"]:
                warnings.append(f"line {i}: side-entity row in cultivation CSV ({r['Protagonist']})")
        if "罗天/23640547" in r["Source_url"] or r["Source_url"].endswith("/23640547"):
            errors.append(f"line {i}: baike URL is 罗天 page, not novel page")
        if r["Novel_en"] == "A Will Eternal" and "23640547" in r["Source_url"]:
            errors.append(f"line {i}: A Will Eternal cites Luo Tian baike")

    # Encounters
    with open(ENCOUNTERS_CSV_PATH, encoding="utf-8") as f:
        enc = list(csv.DictReader(f))
    for i, r in enumerate(enc, start=2):
        if not r.get("Event_id") or not r.get("Event_summary_en", "").strip():
            errors.append(f"encounters line {i}: empty id or summary")

    inv = reason_entities(rows)
    print(f"naming_conflicts: {len(inv['naming_conflicts'])}")
    print(f"timeline_order_clashes: {len(inv['timeline_order_clashes'])}")

    print("\nWARNINGS:")
    for w in warnings:
        print(f"  ! {w}")
    print("\nERRORS:")
    for e in errors:
        print(f"  X {e}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
