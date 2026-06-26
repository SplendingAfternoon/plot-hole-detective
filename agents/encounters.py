"""Cross-novel encounters, plot events, and timeline reasoning."""

from __future__ import annotations

import csv
from typing import Any

from config import ENCOUNTERS_CSV_PATH

ENCOUNTER_FIELDS = [
    "Event_id",
    "Novel_en",
    "Character_en",
    "Other_novel_en",
    "Other_character_en",
    "Event_type",
    "Event_summary_en",
    "Timeline_index",
    "Other_timeline_index",
    "Source_url",
]


def load_encounters() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with open(ENCOUNTERS_CSV_PATH, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["Timeline_index"] = int(row["Timeline_index"] or 0)
            oti = row.get("Other_timeline_index", "")
            row["Other_timeline_index"] = int(oti) if str(oti).strip() else None
            rows.append(row)
    return rows


def analyze_encounters(rows: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    rows = rows or load_encounters()

    cross_novel: list[dict[str, Any]] = []
    plot_events: list[dict[str, Any]] = []
    timeline_paradoxes: list[dict[str, Any]] = []
    protagonist_succession: list[dict[str, Any]] = []

    for r in rows:
        base = {**r, "engine": "encounters_csv"}
        et = r["Event_type"]
        if et in ("cross_novel_reference", "causal_universe"):
            cross_novel.append({**base, "type": "cross_novel_reference"})
        elif et == "plot_event":
            plot_events.append({**base, "type": "plot_event"})
        elif et == "timeline_paradox":
            timeline_paradoxes.append({**base, "type": "timeline_paradox"})
        elif et == "protagonist_succession":
            protagonist_succession.append({**base, "type": "protagonist_succession"})

    # Validate succession chain: Other_timeline_index should equal Timeline_index + 1
    succession_gaps: list[dict[str, Any]] = []
    for s in protagonist_succession:
        ti = s["Timeline_index"]
        oti = s.get("Other_timeline_index")
        if oti is not None and oti != ti + 1:
            succession_gaps.append(
                {
                    "type": "succession_gap",
                    "event_id": s["Event_id"],
                    "from_index": ti,
                    "to_index": oti,
                    "expected": ti + 1,
                    "novel_en": s["Novel_en"],
                    "other_novel_en": s["Other_novel_en"],
                    "source_url": s["Source_url"],
                    "engine": "encounters_csv",
                }
            )

    return {
        "cross_novel_references": cross_novel,
        "plot_events": plot_events,
        "timeline_paradoxes": timeline_paradoxes,
        "protagonist_succession": protagonist_succession,
        "succession_gaps": succession_gaps,
    }
