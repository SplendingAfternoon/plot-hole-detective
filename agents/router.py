"""Light query router — picks which contradiction lens to emphasize."""

from __future__ import annotations

from typing import Any, Literal

Focus = Literal["naming", "timeline", "encounters", "events", "all"]


def route_query(query: str) -> dict[str, Any]:
    q = query.lower()
    scores = {"naming": 0, "timeline": 0, "encounters": 0, "events": 0}

    naming_keys = (
        "第四步", "step 4", "naming", "境界", "realm", "daosource",
        "heaven trampling", "boundless dao", "踏天", "道源",
    )
    timeline_keys = (
        "order", "timeline", "publication", "时间线", "顺序", "出版",
        "reading order", "chronolog", "paradox",
    )
    encounter_keys = (
        "meet", "相遇", "关系", "connection", "cross-novel", "protagonist",
        "王林", "苏铭", "孟浩", "白小纯", "王宝乐", "wang lin", "su ming",
        "meng hao", "bai xiaochun", "handoff", "succession",
    )
    event_keys = (
        "罗天", "luo tian", "curse", "slay", "reconstruct", "plot",
        "event", "斩杀", "重构",
    )

    for key in naming_keys:
        if key in q:
            scores["naming"] += 2
    for key in timeline_keys:
        if key in q:
            scores["timeline"] += 2
    for key in encounter_keys:
        if key in q:
            scores["encounters"] += 2
    for key in event_keys:
        if key in q:
            scores["events"] += 2

    if max(scores.values()) == 0:
        primary: Focus = "all"
    else:
        primary = max(scores, key=scores.get)  # type: ignore[arg-type]

    return {
        "primary_focus": primary,
        "scores": scores,
        "highlight": {
            "naming": primary in ("naming", "all"),
            "timeline": primary in ("timeline", "all"),
            "encounters": primary in ("encounters", "all"),
            "events": primary in ("events", "all"),
        },
    }
