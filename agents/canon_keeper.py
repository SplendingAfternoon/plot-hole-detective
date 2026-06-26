"""Agent 2: CanonKeeper — Senso knowledge base ingest and query."""

from __future__ import annotations

import csv
import json
import time
from typing import Any
from urllib.parse import urlparse

import requests

from config import (
    CSV_PATH,
    ENCOUNTERS_CSV_PATH,
    ERGENVERSE_FOLDER_ID,
    ROOT,
    SENSO_API_KEY,
    SENSO_BASE,
    SENSO_MAX_RESULTS,
)

MIN_EMBEDDED_TEXT_LEN = 150

STEP4_TOUTIAO_URL = "https://www.toutiao.com/article/7614482931377111579/"

STEP4_TOUTIAO_ROWS: list[dict[str, Any]] = [
    {
        "Novel_en": "Pursuit of the Truth",
        "Novel_cn": "求魔",
        "Protagonist": "Su Ming",
        "Step": 4,
        "Realm_en": "Boundless Dao",
        "Realm_cn": "灭生境",
        "Chapter": "",
        "Source_url": STEP4_TOUTIAO_URL,
        "Language": "zh",
        "Pub_index": 2,
        "Timeline_index": 1,
        "Fan_mislabel": 0,
    },
    {
        "Novel_en": "Renegade Immortal",
        "Novel_cn": "仙逆",
        "Protagonist": "Wang Lin",
        "Step": 4,
        "Realm_en": "Heaven Trampling",
        "Realm_cn": "踏天境",
        "Chapter": "",
        "Source_url": STEP4_TOUTIAO_URL,
        "Language": "zh",
        "Pub_index": 1,
        "Timeline_index": 2,
        "Fan_mislabel": 0,
    },
    {
        "Novel_en": "I Shall Seal the Heavens",
        "Novel_cn": "我欲封天",
        "Protagonist": "Meng Hao",
        "Step": 4,
        "Realm_en": "Daosource",
        "Realm_cn": "道源",
        "Chapter": "",
        "Source_url": STEP4_TOUTIAO_URL,
        "Language": "zh",
        "Pub_index": 3,
        "Timeline_index": 3,
        "Fan_mislabel": 0,
    },
]

CSV_FIELDS = [
    "Novel_en",
    "Novel_cn",
    "Protagonist",
    "Step",
    "Realm_en",
    "Realm_cn",
    "Chapter",
    "Source_url",
    "Language",
    "Pub_index",
    "Timeline_index",
    "Fan_mislabel",
]


def _headers() -> dict[str, str]:
    return {"X-API-Key": SENSO_API_KEY, "Content-Type": "application/json"}


def _source_domain(url: str) -> str:
    return urlparse(url).netloc or url


def load_csv_rows() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with open(CSV_PATH, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["Step"] = int(row["Step"])
            row["Chapter"] = (row.get("Chapter") or "").strip()
            row["Pub_index"] = int(row["Pub_index"])
            row["Timeline_index"] = int(row["Timeline_index"])
            row["Fan_mislabel"] = int(row.get("Fan_mislabel") or 0)
            rows.append(row)
    return rows


def write_csv_rows(rows: list[dict[str, Any]]) -> None:
    with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows({k: row[k] for k in CSV_FIELDS} for row in rows)


def step4_canon_domains(rows: list[dict[str, Any]] | None = None) -> set[str]:
    rows = rows or load_csv_rows()
    return {
        _source_domain(r["Source_url"])
        for r in rows
        if r["Step"] == 4
    }


def ensure_step4_multi_source_rows() -> dict[str, Any]:
    rows = load_csv_rows()
    existing = {(r["Novel_en"], r["Step"], r["Source_url"]) for r in rows}
    added = 0
    for row in STEP4_TOUTIAO_ROWS:
        key = (row["Novel_en"], row["Step"], row["Source_url"])
        if key not in existing:
            rows.append(row)
            existing.add(key)
            added += 1

    domains = step4_canon_domains(rows)
    if len(domains) < 2:
        raise ValueError(f"Step 4 needs >=2 source domains; got {domains}")

    if added:
        write_csv_rows(rows)

    return {
        "added_rows": added,
        "step4_domains": sorted(domains),
        "step4_canon_rows": sum(1 for r in rows if r["Step"] == 4),
    }


def _encounters_as_senso_doc() -> dict[str, str]:
    lines = ["Ergenverse cross-novel encounters and timeline (structured source dump):\n"]
    with open(ENCOUNTERS_CSV_PATH, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            lines.append(
                f"- [{row['Event_id']}] {row['Event_type']}: "
                f"{row['Character_en']} ({row['Novel_en']})"
                + (
                    f" ↔ {row['Other_character_en']} ({row['Other_novel_en']})"
                    if row.get("Other_novel_en")
                    else ""
                )
                + f" — {row['Event_summary_en']} "
                f"(timeline {row['Timeline_index']}, source: {row['Source_url']})"
            )
    return {
        "title": "ergenverse-encounters-structured",
        "text": "\n".join(lines)[:12000],
    }


def ingest_encounter_corpus() -> dict[str, Any]:
    """Ingest encounters CSV + timeline markdown into Senso for richer Q&A."""
    from pathlib import Path

    from config import ROOT

    docs: list[dict[str, str]] = [_encounters_as_senso_doc()]
    timeline_md = ROOT / "data" / "sources" / "ergenverse-encounters-timeline.md"
    if timeline_md.exists():
        docs.append(
            {
                "title": "ergenverse-encounters-timeline",
                "text": timeline_md.read_text(encoding="utf-8")[:12000],
            }
        )
    ingested = ingest_documents(docs)
    return {"senso_ingested": len(ingested), "documents": len(docs)}


def ingest_step4_sources() -> dict[str, Any]:
    csv_info = ensure_step4_multi_source_rows()
    encounter_info = ingest_encounter_corpus()
    return {**csv_info, **encounter_info}


def ingest_raw(title: str, text: str, folder_id: str | None = None) -> dict[str, Any]:
    """Ingest document — text body must contain facts; Senso does not fetch URLs."""
    if len(text.strip()) < 40:
        raise ValueError(f"Senso document '{title}' too short — embed content, not URLs only")
    payload: dict[str, Any] = {"title": title, "text": text}
    if folder_id:
        payload["kb_folder_node_id"] = folder_id
    r = requests.post(
        f"{SENSO_BASE}/org/kb/raw", headers=_headers(), json=payload, timeout=90
    )
    r.raise_for_status()
    return r.json()


def csv_row_to_embedded_text(row: dict[str, Any]) -> str:
    """One CSV row as a self-contained Senso fact (no hyperlink dependency)."""
    return (
        f"CANON FACT — Ergenverse cultivation / timeline row\n"
        f"Novel: {row['Novel_en']} ({row['Novel_cn']})\n"
        f"Protagonist: {row['Protagonist']}\n"
        f"Cultivation step: {row['Step']}\n"
        f"Realm (English): {row['Realm_en']}\n"
        f"Realm (Chinese): {row['Realm_cn']}\n"
        f"Publication order index: {row['Pub_index']}\n"
        f"Timeline order index: {row['Timeline_index']}\n"
        f"Language: {row['Language']}\n"
        f"Source attribution (metadata only): {row['Source_url']}\n"
    )


def ingest_csv_rows_corpus() -> dict[str, Any]:
    """Ingest every CSV row as embedded text so Senso can answer from structured canon."""
    rows = load_csv_rows()
    docs = [
        {
            "title": (
                f"ergenverse-csv-{row['Novel_en'][:18]}-s{row['Step']}-"
                f"{row['Realm_cn'][:10]}"
            ),
            "text": csv_row_to_embedded_text(row),
        }
        for row in rows
    ]
    ingested = ingest_documents(docs)
    return {"csv_rows": len(rows), "senso_ingested": len(ingested)}


def _curated_source_documents() -> list[dict[str, str]]:
    """Hand-authored JSON sources with embedded facts (not hyperlinks)."""
    docs: list[dict[str, str]] = []
    raw_path = ROOT / "data" / "sources" / "senso_raw_step4.json"
    if raw_path.exists():
        data = json.loads(raw_path.read_text(encoding="utf-8-sig"))
        text = (data.get("text") or "").strip()
        if len(text) >= MIN_EMBEDDED_TEXT_LEN:
            docs.append(
                {
                    "title": data.get("title", "ergenverse-step4-naming"),
                    "text": text[:12000],
                }
            )
    return docs


def _validate_embedded_docs(docs: list[dict[str, str]]) -> tuple[list[dict[str, str]], int]:
    """Drop documents that are too short for Senso (hyperlink-only stubs)."""
    ok: list[dict[str, str]] = []
    skipped = 0
    for doc in docs:
        text = (doc.get("text") or "").strip()
        # Must have substantive body beyond a lone URL line
        body_without_urls = "\n".join(
            line for line in text.splitlines()
            if line.strip() and not line.strip().startswith(("http://", "https://", "Source:"))
        )
        if len(body_without_urls) < MIN_EMBEDDED_TEXT_LEN:
            skipped += 1
            continue
        ok.append(doc)
    return ok, skipped


def refresh_senso_kb(
    include_harvest: bool = True,
    include_local_md: bool = True,
    include_extract: bool = True,
) -> dict[str, Any]:
    """
    Full Senso refresh with embedded text only (Senso cannot fetch URLs).

    Layers ingested:
      1. Every CSV row as a fact document
      2. Encounters CSV + timeline markdown
      3. Local curated markdown + senso_raw_step4.json
      4. Tavily extract on friendly domains (full page text)
      5. Tavily harvest snippets (>=150 chars only)
    """
    from agents import archivist, enrichment

    summary: dict[str, Any] = {}
    summary["csv"] = ingest_csv_rows_corpus()
    summary["encounters"] = ingest_encounter_corpus()

    if include_local_md:
        local = archivist.local_documents() + _curated_source_documents()
        local, skip = _validate_embedded_docs(local)
        summary["local_docs"] = len(local)
        summary["local_skipped_thin"] = skip
        summary["local_ingested"] = len(ingest_documents(local)) if local else 0

    if include_extract:
        extract_docs, skip = _validate_embedded_docs(archivist.extract_documents())
        summary["extract_docs"] = len(extract_docs)
        summary["extract_skipped_thin"] = skip
        summary["extract_ingested"] = (
            len(ingest_documents(extract_docs)) if extract_docs else 0
        )

    if include_harvest:
        hits = enrichment.load_harvest()
        if not hits:
            hits = enrichment.harvest_searches(max_results=5)
            enrichment.save_harvest(hits)
        rich = [
            h for h in hits
            if h.get("content") and len(h["content"].strip()) >= MIN_EMBEDDED_TEXT_LEN
        ]
        summary["harvest_hits"] = len(hits)
        summary["harvest_skipped_thin"] = len(hits) - len(rich)
        docs = enrichment.hits_to_senso_documents(rich)
        summary["harvest_docs"] = len(docs)
        summary["harvest_ingested"] = len(ingest_documents(docs)) if docs else 0

    return summary


def query(
    question: str,
    max_results: int | None = None,
    answer_in_english: bool = True,
    folder_id: str | None = None,
) -> dict[str, Any]:
    max_results = max_results or SENSO_MAX_RESULTS
    prompt = question
    if answer_in_english:
        prompt = (
            f"{question}\n\n"
            "Answer in English only using the embedded knowledge base text. "
            "Do not invent facts not present in retrieved chunks. "
            "Focus on cross-novel timeline, character connections, cultivation steps, "
            "and plot events. "
            "Put Chinese names in parentheses (e.g. Wang Lin (王林)). "
            "Cite which document title your facts came from."
        )
    payload: dict[str, Any] = {
        "query": prompt,
        "max_results": max_results,
    }
    fid = folder_id or ERGENVERSE_FOLDER_ID
    if fid:
        payload["kb_folder_node_id"] = fid
    r = requests.post(
        f"{SENSO_BASE}/org/search",
        headers=_headers(),
        json=payload,
        timeout=90,
    )
    r.raise_for_status()
    return r.json()


def ingest_documents(docs: list[dict[str, str]]) -> list[dict[str, Any]]:
    results = []
    for doc in docs:
        try:
            body = ingest_raw(
                title=doc["title"],
                text=doc["text"],
                folder_id=ERGENVERSE_FOLDER_ID,
            )
            results.append(body)
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 409:
                results.append({"title": doc["title"], "skipped": "duplicate"})
            else:
                raise
        time.sleep(1.5)
    return results
