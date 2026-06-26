"""Pre-flight: verify stack, refresh Prometheux concept runs, print dashboard cheat sheet."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

import prometheux_chain as px  # noqa: E402

from agents import detective  # noqa: E402
from config import CSV_PATH, JARVISPY_URL, PMTX_TOKEN, PROMETHEUX_PROJECT_ID  # noqa: E402

DEMO_CONCEPTS = [
    ("naming_conflict", "Step-4 naming splits (novel pairs)"),
    ("order_conflict", "Publication vs timeline order"),
    ("causal_chain", "Protagonist / era handoffs"),
    ("cross_source_conflict", "Cross-source realm clashes"),
    ("data_quality", "Missing chapter evidence (optional)"),
]

SKIP_CONCEPTS = ["fan_mislabel_detected"]


def _configure() -> None:
    os.environ["PMTX_TOKEN"] = PMTX_TOKEN
    px.config.set("JARVISPY_URL", JARVISPY_URL)


def _csv_rows() -> int:
    return sum(1 for _ in CSV_PATH.open(encoding="utf-8")) - 1


def _fetch_count(concept: str) -> int:
    fetched = px.fetch_results(PROMETHEUX_PROJECT_ID, concept, page_size=200)
    return len(fetched.get("results", {}).get("facts", []) or [])


def _run_concept(concept: str) -> int:
    for attempt in range(3):
        try:
            detective._fetch_concept(concept)  # noqa: SLF001
            return _fetch_count(concept)
        except Exception as exc:
            if "409" in str(exc) and attempt < 2:
                time.sleep(10)
                continue
            raise
    return 0


def main() -> int:
    _configure()
    rows = _csv_rows()
    print("=" * 60)
    print("PROMETHEUX DEMO PREP")
    print("=" * 60)
    print(f"Project: {PROMETHEUX_PROJECT_ID}")
    print(f"Local CSV: {rows} rows → {CSV_PATH.name}")

    try:
        px.save_project(
            project_id=PROMETHEUX_PROJECT_ID,
            project_name="Plot Hole Detective — Ergenverse Canon Graph",
            description=(
                "Ergenverse (耳根宇宙): six novels, one cultivation ladder. "
                "Structured CSV + Vadalog concepts for naming splits, timeline order, "
                "protagonist handoffs, and cross-source clashes. "
                f"Source: ergenverse_entities_2.csv ({rows} rows)."
            ),
        )
        print("Project description updated for dashboard header.")
    except Exception as exc:
        print(f"Project description update skipped: {exc}")

    try:
        detective.upload_csv_to_prometheux()
        print("API CSV upload: OK")
    except Exception as exc:
        print(f"API CSV upload: skipped ({exc.__class__.__name__}) — use manual disk upload")

    print("\nConcept row counts (persisted):")
    for concept, label in DEMO_CONCEPTS:
        try:
            n = _run_concept(concept)
            print(f"  ✓ {concept}: {n} rows — {label}")
        except Exception as exc:
            print(f"  ✗ {concept}: {exc}")

    for concept in SKIP_CONCEPTS:
        try:
            n = _fetch_count(concept)
            print(f"  (skip) {concept}: {n} rows — not shown in demo")
        except Exception as exc:
            print(f"  (skip) {concept}: {exc}")

    inv = detective.investigate()
    print(
        f"\nDetective: engine={inv.get('engine')} "
        f"naming={len(inv.get('naming_conflicts', []))} "
        f"order={len(inv.get('timeline_order_clashes', []))} "
        f"causal={len(inv.get('protagonist_succession_px', []))}"
    )
    print("\nDashboard script: docs/PROMETHEUX_DASHBOARD.md")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
