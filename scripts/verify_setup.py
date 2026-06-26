"""Smoke-test Tavily, Senso, and Prometheux."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from agents import archivist, canon_keeper, detective, encounters  # noqa: E402


def main() -> int:
    ok = True

    print("=== Tavily ===")
    try:
        r = archivist.live_search("Ergenverse Wang Lin Su Ming timeline", max_results=3)
        print(f"OK — {len(r.get('results', []))} relevant hit(s)")
    except Exception as exc:
        ok = False
        print(f"FAIL — {exc}")

    print("\n=== Senso ===")
    try:
        r = canon_keeper.query("How does Meng Hao relate to Wang Lin across novels?")
        ans = r.get("answer", "")
        print(f"OK — {ans[:140]}...")
    except Exception as exc:
        ok = False
        print(f"FAIL — {exc}")

    print("\n=== Encounters CSV ===")
    enc = encounters.analyze_encounters()
    print(
        f"OK — cross_novel={len(enc['cross_novel_references'])} "
        f"events={len(enc['plot_events'])} paradox={len(enc['timeline_paradoxes'])}"
    )

    print("\n=== Prometheux + Detective ===")
    try:
        inv = detective.investigate()
        print(
            f"engine={inv.get('engine')} naming={len(inv.get('naming_conflicts', []))} "
            f"cross_novel={len(inv.get('cross_novel_references', []))}"
        )
    except Exception as exc:
        ok = False
        print(f"FAIL — {exc}")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
