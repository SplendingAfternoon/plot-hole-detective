"""Agent 3: Detective — Prometheux + structured canon/encounter reasoning."""

from __future__ import annotations

import csv
import os
from itertools import combinations
from typing import Any

import prometheux_chain as px
from dotenv import load_dotenv
from prometheux_chain.data.database import Database

from agents import encounters
from config import CSV_PATH, JARVISPY_URL, PMTX_TOKEN, PROMETHEUX_CSV_NAME, PROMETHEUX_PROJECT_ID, ROOT

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

PROMETHEUX_CONCEPTS: dict[str, str] = {
    "naming_conflict": "naming_conflicts",
    "order_conflict": "timeline_order_clashes",
    "cross_source_conflict": "cross_source_conflicts",
    "causal_chain": "protagonist_succession_px",
}


def _configure_px() -> None:
    os.environ["PMTX_TOKEN"] = PMTX_TOKEN
    px.config.set("JARVISPY_URL", JARVISPY_URL)


def _chapter_field(raw: str | None) -> str:
    return (raw or "").strip()


def load_rows() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with open(CSV_PATH, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["Step"] = int(row["Step"])
            row["Chapter"] = _chapter_field(row.get("Chapter"))
            row["Pub_index"] = int(row["Pub_index"])
            row["Timeline_index"] = int(row["Timeline_index"])
            row["Fan_mislabel"] = int(row.get("Fan_mislabel") or 0)
            rows.append(row)
    return rows


def _canon_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [r for r in rows if r["Fan_mislabel"] == 0]


def reason_entities(rows: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    rows = rows or load_rows()
    canon = _canon_rows(rows)

    naming: list[dict[str, Any]] = []
    cross_source: list[dict[str, Any]] = []
    by_step: dict[int, list[dict[str, Any]]] = {}
    for r in canon:
        by_step.setdefault(r["Step"], []).append(r)

    for step, group in by_step.items():
        for a, b in combinations(group, 2):
            if a["Realm_en"] != b["Realm_en"]:
                naming.append(
                    {
                        "type": "naming_conflict",
                        "step": step,
                        "novel_en_1": a["Novel_en"],
                        "realm_en_1": a["Realm_en"],
                        "source_1": a["Source_url"],
                        "novel_en_2": b["Novel_en"],
                        "realm_en_2": b["Realm_en"],
                        "source_2": b["Source_url"],
                        "engine": "local_csv",
                    }
                )
            if (
                a["Source_url"] != b["Source_url"]
                and a["Novel_en"] < b["Novel_en"]
                and a["Realm_en"] != b["Realm_en"]
            ):
                cross_source.append(
                    {
                        "type": "cross_source_conflict",
                        "step": step,
                        "novel_en_1": a["Novel_en"],
                        "realm_en_1": a["Realm_en"],
                        "source_url_1": a["Source_url"],
                        "novel_en_2": b["Novel_en"],
                        "realm_en_2": b["Realm_en"],
                        "source_url_2": b["Source_url"],
                        "engine": "local_csv",
                    }
                )

    timeline_order_clashes = [
        {
            "type": "timeline_order_clash",
            "novel_en": r["Novel_en"],
            "novel_cn": r["Novel_cn"],
            "protagonist": r["Protagonist"],
            "pub_index": r["Pub_index"],
            "timeline_index": r["Timeline_index"],
            "gap": r["Pub_index"] - r["Timeline_index"],
            "note": (
                "Published later in the series but occurs earlier in-universe"
                if r["Pub_index"] > r["Timeline_index"]
                else "Published earlier but occurs later in-universe"
            ),
            "source_url": r["Source_url"],
            "engine": "local_csv",
        }
        for r in canon
        if r["Pub_index"] != r["Timeline_index"]
    ]

    seen: set[str] = set()
    chain: list[dict[str, Any]] = []
    for r in sorted(canon, key=lambda x: x["Timeline_index"]):
        if r["Novel_en"] in seen:
            continue
        seen.add(r["Novel_en"])
        chain.append(
            {
                "timeline_index": r["Timeline_index"],
                "novel_en": r["Novel_en"],
                "protagonist": r["Protagonist"],
                "pub_index": r["Pub_index"],
                "source_url": r["Source_url"],
            }
        )

    succession_links: list[dict[str, Any]] = []
    for a, b in zip(chain, chain[1:]):
        succession_links.append(
            {
                "type": "protagonist_succession",
                "from_novel_en": a["novel_en"],
                "from_protagonist": a["protagonist"],
                "from_timeline_index": a["timeline_index"],
                "to_novel_en": b["novel_en"],
                "to_protagonist": b["protagonist"],
                "to_timeline_index": b["timeline_index"],
                "source_url": a["source_url"],
                "engine": "local_csv",
            }
        )

    return {
        "naming_conflicts": naming,
        "cross_source_conflicts": cross_source,
        "timeline_order_clashes": timeline_order_clashes,
        "protagonist_succession": succession_links,
    }


def _rows_from_run(result: dict[str, Any], predicate: str) -> list[list[Any]]:
    rs = result.get("evaluation_results", {}).get("resultSet", {})
    return rs.get(predicate, []) or []


def _rows_from_fetch(predicate: str) -> tuple[list[list[Any]], list[str]]:
    fetched = px.fetch_results(PROMETHEUX_PROJECT_ID, predicate, page_size=100)
    results = fetched.get("results", {})
    return results.get("facts", []) or [], results.get("columnNames", []) or []


def _fetch_concept(concept: str) -> list[dict[str, Any]]:
    result = px.run_concept(
        PROMETHEUX_PROJECT_ID, concept, force_rerun=True, persist_outputs=True
    )
    rows = _rows_from_run(result, concept)
    cols = result.get("evaluation_results", {}).get("columnNames", {}).get(concept, [])
    if not rows:
        rows, cols = _rows_from_fetch(concept)
    return [
        {**dict(zip(cols, row)), "type": concept, "engine": "prometheux"}
        for row in rows
    ]


def run_prometheux_concepts() -> dict[str, Any]:
    _configure_px()
    out: dict[str, Any] = {v: [] for v in PROMETHEUX_CONCEPTS.values()}
    errors: list[dict[str, str]] = []
    for concept, out_key in PROMETHEUX_CONCEPTS.items():
        try:
            out[out_key] = _fetch_concept(concept)
        except Exception as exc:
            errors.append({concept: str(exc)})
    if errors:
        out["errors"] = errors
    if any(out[k] for k in PROMETHEUX_CONCEPTS.values()):
        out["engine"] = "prometheux"
    return out


def investigate() -> dict[str, Any]:
    local = {**reason_entities(), **encounters.analyze_encounters()}
    try:
        px_out = run_prometheux_concepts()
    except Exception as exc:
        local["engine"] = "local_csv"
        local["prometheux_errors"] = [str(exc)]
        return local

    if px_out.get("engine") == "prometheux":
        for concept, out_key in PROMETHEUX_CONCEPTS.items():
            if px_out.get(out_key):
                local[out_key] = px_out[out_key]
        local["engine"] = "prometheux"
        local["prometheux_project_id"] = PROMETHEUX_PROJECT_ID
        if px_out.get("errors"):
            local["prometheux_errors"] = px_out["errors"]
        return local

    local["engine"] = "local_csv"
    return local


reasoning_fallback = reason_entities


def upload_csv_to_prometheux() -> dict[str, Any]:
    _configure_px()
    content = CSV_PATH.read_text(encoding="utf-8")
    last_error: Exception | None = None
    for host in (f"disk/project_{PROMETHEUX_PROJECT_ID}", "disk"):
        try:
            db = Database(
                database_type="csv",
                host=host,
                database_name=PROMETHEUX_CSV_NAME,
                options={"content": content, "useHeaders": "true"},
            )
            return px.connect_sources(database_payload=db, compute_row_count=True)
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"Prometheux CSV upload failed: {last_error}")
