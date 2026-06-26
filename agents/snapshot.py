"""Record-mode snapshot helpers (query overlay without full pipeline)."""

from __future__ import annotations

from typing import Any

from agents.router import route_query


def _detective_label(engine: str | None = None) -> str:
    if engine == "prometheux":
        return "Detective (Prometheux)"
    return "Detective (local CSV)"


def summarize_investigation(investigation: dict[str, Any], routing: dict[str, Any]) -> str:
    enc = len(investigation.get("cross_novel_references", []))
    ev = len(investigation.get("plot_events", []))
    tp = len(investigation.get("timeline_paradoxes", []))
    succ = len(investigation.get("protagonist_succession", []))
    n = len(investigation.get("naming_conflicts", []))
    engine = investigation.get("engine", "unknown")
    focus = routing.get("primary_focus", "all")

    if focus in ("encounters", "all") and enc:
        first = investigation["cross_novel_references"][0]
        return (
            f"{enc} cross-novel link(s): {first.get('Character_en')} ({first.get('Novel_en')}) "
            f"→ {first.get('Other_character_en')} ({first.get('Other_novel_en')}) — "
            f"{first.get('Event_summary_en', '')[:80]}… ({engine})."
        )
    if focus in ("events", "all") and ev:
        e = investigation["plot_events"][0]
        return (
            f"{ev} universe plot event(s): {e.get('Character_en')} — "
            f"{e.get('Event_summary_en', '')[:100]}… ({engine})."
        )
    if focus in ("timeline", "all") and tp:
        p = investigation["timeline_paradoxes"][0]
        return (
            f"{tp} timeline paradox(es): {p.get('Event_summary_en', '')[:100]}… ({engine})."
        )
    if succ:
        return (
            f"Protagonist chain ({succ} links): Su Ming → … → Xu Qing across {succ + 1} novels ({engine})."
        )
    if n:
        first = investigation["naming_conflicts"][0]
        return (
            f"{n} Step-{first.get('step', 4)} naming conflict(s) "
            f"({first.get('realm_en_1')} vs {first.get('realm_en_2')}) via {engine}."
        )
    return f"Encounters={enc}, events={ev}, paradox={tp}, naming={n} ({engine})."


def apply_query_overlay(data: dict[str, Any], query: str) -> dict[str, Any]:
    """Re-route verdict focus when query changes in record mode."""
    out = dict(data)
    routing = route_query(query)
    out["query"] = query
    out["routing"] = routing
    inv = out.get("investigation", {})
    if inv:
        out["summary"] = summarize_investigation(inv, routing)
    if not out.get("agent_steps"):
        canon_ok = bool(out.get("agents", {}).get("canon_keeper"))
        engine = inv.get("engine", "n/a")
        out["agent_steps"] = [
            {
                "agent": "archivist",
                "label": "Archivist (Tavily)",
                "status": "skipped",
                "detail": "record snapshot",
                "duration_ms": 0,
            },
            {
                "agent": "canon_keeper",
                "label": "CanonKeeper (Senso)",
                "status": "ok" if canon_ok else "skipped",
                "detail": "from snapshot" if canon_ok else "not in snapshot",
                "duration_ms": 0,
            },
            {
                "agent": "detective",
                "label": _detective_label(engine),
                "status": "ok",
                "detail": f"via {engine}",
                "duration_ms": 0,
            },
        ]
    return out
