"""Orchestrate Archivist → CanonKeeper → Detective."""

from __future__ import annotations

import json
import time
from typing import Any

from agents import archivist, canon_keeper, detective, encounters
from agents._timeouts import call_with_timeout
from agents.router import route_query
from config import API_TIMEOUT_SEC, DEMO_CACHE_PATH


def _detective_label(engine: str | None = None) -> str:
    if engine == "prometheux":
        return "Detective (Prometheux)"
    return "Detective (local CSV)"


def _step(
    steps: list[dict[str, Any]],
    agent: str,
    label: str,
    started: float,
    status: str,
    detail: str = "",
    error: str | None = None,
) -> None:
    steps.append(
        {
            "agent": agent,
            "label": label,
            "status": status,
            "duration_ms": int((time.perf_counter() - started) * 1000),
            "detail": detail,
            "error": error,
        }
    )


def run_pipeline(
    query: str = "耳根宇宙第四步境界在不同小说里叫什么？",
    use_live_fetch: bool = True,
    ingest_new_sources: bool = False,
) -> dict[str, Any]:
    routing = route_query(query)
    result: dict[str, Any] = {
        "query": query,
        "routing": routing,
        "agents": {},
        "agent_steps": [],
    }
    steps = result["agent_steps"]
    investigation: dict[str, Any] = {
        **detective.reason_entities(),
        **encounters.analyze_encounters(),
    }

    t_csv = time.perf_counter()
    try:
        step4_info = canon_keeper.ensure_step4_multi_source_rows()
        result["agents"]["canon_keeper_csv"] = step4_info
        _step(
            steps,
            "canon_keeper_csv",
            "CanonKeeper CSV (Step 4 domains)",
            t_csv,
            "ok",
            f"{len(step4_info['step4_domains'])} domain(s): {', '.join(step4_info['step4_domains'])}",
        )
    except Exception as exc:
        result["agents"]["canon_keeper_csv_error"] = str(exc)
        _step(
            steps,
            "canon_keeper_csv",
            "CanonKeeper CSV (Step 4 domains)",
            t_csv,
            "error",
            error=str(exc),
        )

    if use_live_fetch:
        t0 = time.perf_counter()
        try:
            search_hits = call_with_timeout(
                archivist.live_search, API_TIMEOUT_SEC, query, 5
            )
            hits = search_hits.get("results", [])[:5]
            result["agents"]["archivist_search"] = hits
            _step(
                steps,
                "archivist",
                "Archivist (Tavily)",
                t0,
                "ok",
                f"{len(hits)} search hit(s)",
            )
        except Exception as exc:
            result["agents"]["archivist_search_error"] = str(exc)
            _step(
                steps,
                "archivist",
                "Archivist (Tavily)",
                t0,
                "error",
                error=str(exc),
            )

        if ingest_new_sources:
            t1 = time.perf_counter()
            try:
                refresh = call_with_timeout(
                    canon_keeper.refresh_senso_kb,
                    API_TIMEOUT_SEC * 6,
                )
                result["agents"]["archivist_ingest"] = refresh
                _step(
                    steps,
                    "archivist_ingest",
                    "Senso full refresh",
                    t1,
                    "ok",
                    (
                        f"csv={refresh.get('csv', {}).get('senso_ingested', 0)} "
                        f"harvest={refresh.get('harvest_ingested', 0)} "
                        f"extract={refresh.get('extract_ingested', 0)}"
                    ),
                )
            except Exception as exc:
                result["agents"]["archivist_ingest_error"] = str(exc)
                _step(
                    steps,
                    "archivist_ingest",
                    "Archivist ingest",
                    t1,
                    "error",
                    error=str(exc),
                )
    else:
        _step(
            steps,
            "archivist",
            "Archivist (Tavily)",
            time.perf_counter(),
            "skipped",
            "record mode — using snapshot",
        )

    t2 = time.perf_counter()
    try:
        senso = call_with_timeout(canon_keeper.query, API_TIMEOUT_SEC, query)
        result["agents"]["canon_keeper"] = {
            "answer": senso.get("answer"),
            "sources": [
                {"title": r.get("title"), "score": r.get("score")}
                for r in senso.get("results", [])[:5]
            ],
        }
        _step(
            steps,
            "canon_keeper",
            "CanonKeeper (Senso)",
            t2,
            "ok",
            f"{len(senso.get('results', []))} source(s)",
        )
    except Exception as exc:
        result["agents"]["canon_keeper_error"] = str(exc)
        _step(
            steps,
            "canon_keeper",
            "CanonKeeper (Senso)",
            t2,
            "error",
            error=str(exc),
        )

    t3 = time.perf_counter()
    try:
        investigation = call_with_timeout(
            detective.investigate, API_TIMEOUT_SEC * 2
        )
        result["investigation"] = investigation
        engine = investigation.get("engine", "unknown")
        n = len(investigation.get("naming_conflicts", []))
        enc = len(investigation.get("cross_novel_references", []))
        ev = len(investigation.get("plot_events", []))
        tp = len(investigation.get("timeline_paradoxes", []))
        tl = len(investigation.get("timeline_order_clashes", []))
        _step(
            steps,
            "detective",
            _detective_label(engine),
            t3,
            "ok",
            f"{enc} cross-novel · {ev} events · {tp} paradox · {n} naming · {tl} timeline via {engine}",
        )
    except Exception as exc:
        result["agents"]["detective_error"] = str(exc)
        investigation = {**detective.reason_entities(), **encounters.analyze_encounters()}
        investigation["engine"] = "local_csv"
        investigation["prometheux_note"] = f"Detective timeout/error: {exc}"
        result["investigation"] = investigation
        _step(
            steps,
            "detective",
            _detective_label("local_csv"),
            t3,
            "error",
            error=str(exc),
        )

    result["summary"] = summarize_investigation(investigation, routing)
    return result


from agents.snapshot import apply_query_overlay, summarize_investigation


def load_demo_cache() -> dict[str, Any]:
    if DEMO_CACHE_PATH.exists():
        return json.loads(DEMO_CACHE_PATH.read_text(encoding="utf-8"))
    return run_pipeline(use_live_fetch=True)


def save_demo_cache(data: dict[str, Any] | None = None) -> dict[str, Any]:
    data = data or run_pipeline(use_live_fetch=True)
    DEMO_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    DEMO_CACHE_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return data
