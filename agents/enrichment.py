"""Harvest Tavily search results and ingest full embedded text into Senso."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from agents.enrichment_queries import ALL_ENRICHMENT_QUERIES, CSV_FIELDS, NOVEL_META
from agents.archivist import search, _is_ergenverse_hit
from config import EXTRACT_URLS, ROOT, SOURCE_URLS

HARVEST_DIR = ROOT / "data" / "sources" / "tavily_harvest"
MIN_CONTENT_LEN = 150  # match archivist MIN_SNIPPET_LEN — skip URL-only / snippet stubs

# Canonical citation URLs (do not use harvest domain if it resolves to wrong topic)
CANON_TOUTIAO_STEP4 = SOURCE_URLS[0]
CANON_BILI_LADDER = next(u for u in EXTRACT_URLS if "bilibili.com/read" in u)
CANON_BAIKE_AWE = "https://baike.baidu.com/item/%E4%B8%80%E5%BF%B5%E6%B0%B8%E6%81%92/19615722"
CANON_NET163 = next(u for u in EXTRACT_URLS if "163.com" in u)


def _domain(url: str) -> str:
    return urlparse(url).netloc.lower()


def _is_chinese_priority(url: str) -> bool:
    d = _domain(url)
    return any(
        x in d
        for x in (
            "zhihu.com",
            "toutiao.com",
            "baike.baidu.com",
            "bilibili.com",
            "163.com",
            "sohu.com",
            "chinawriter.com.cn",
        )
    )


def harvest_searches(
    queries: list[str] | None = None,
    max_results: int = 5,
) -> list[dict[str, Any]]:
    """Run Tavily searches; return hits with embedded content (not URL-only)."""
    queries = queries or ALL_ENRICHMENT_QUERIES
    seen: set[str] = set()
    hits: list[dict[str, Any]] = []

    for q in queries:
        try:
            resp = search(q, max_results=max_results)
        except Exception as exc:
            hits.append({"query": q, "error": str(exc)})
            continue
        for item in resp.get("results", []):
            if not _is_ergenverse_hit(item):
                continue
            url = item.get("url", "")
            content = (item.get("content") or "").strip()
            if len(content) < MIN_CONTENT_LEN:
                continue
            if url and url in seen:
                continue
            if url:
                seen.add(url)
            hits.append(
                {
                    "query": q,
                    "url": url,
                    "title": item.get("title", ""),
                    "content": content[:15000],
                    "score": item.get("score"),
                    "priority": "zh" if _is_chinese_priority(url) else "en",
                }
            )
        time.sleep(0.4)
    return hits


def save_harvest(hits: list[dict[str, Any]]) -> Path:
    HARVEST_DIR.mkdir(parents=True, exist_ok=True)
    path = HARVEST_DIR / "latest_harvest.json"
    path.write_text(json.dumps(hits, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_harvest() -> list[dict[str, Any]]:
    path = HARVEST_DIR / "latest_harvest.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def hits_to_senso_documents(hits: list[dict[str, Any]]) -> list[dict[str, str]]:
    """
    Senso cannot follow hyperlinks — each doc must embed the full extracted text.
  Skips hits whose content is too short to be useful (URL-only stubs).
    """
    docs: list[dict[str, str]] = []
    for i, hit in enumerate(hits):
        if hit.get("error") or not hit.get("content"):
            continue
        content = hit["content"].strip()
        if len(content) < MIN_CONTENT_LEN:
            continue
        url = hit.get("url", f"harvest-{i}")
        title = hit.get("title") or url
        safe = re.sub(r"[^\w\-]+", "-", title)[:60]
        body = (
            f"TITLE: {title}\n"
            f"SOURCE_URL: {url}\n"
            f"SEARCH_QUERY: {hit.get('query', '')}\n"
            f"PRIORITY: {hit.get('priority', 'zh')}\n\n"
            f"--- EMBEDDED CONTENT (Senso reads this block only) ---\n\n"
            f"{content}"
        )
        docs.append(
            {
                "title": f"ergenverse-harvest-{safe}",
                "text": body[:12000],
                "url": url,
            }
        )
    return docs


def _row(
    novel_en: str,
    step: int,
    realm_en: str,
    realm_cn: str,
    source_url: str,
    language: str,
    protagonist: str | None = None,
    chapter: str = "",
    fan_mislabel: int = 0,
) -> dict[str, Any]:
    cn, mc, pub, tl = NOVEL_META[novel_en]
    return {
        "Novel_en": novel_en,
        "Novel_cn": cn,
        "Protagonist": protagonist or mc,
        "Step": step,
        "Realm_en": realm_en,
        "Realm_cn": realm_cn,
        "Chapter": chapter,  # intentionally blank — we do not scrape full novels
        "Source_url": source_url,
        "Language": language,
        "Pub_index": pub,
        "Timeline_index": tl,
        "Fan_mislabel": fan_mislabel,
    }


def build_expanded_csv_rows(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Curated ergenverse ladder rows — protagonist cultivation steps only.
    Side characters / artifacts belong in Senso harvest, not structured CSV.
    """
    by_domain: dict[str, str] = {}
    for h in hits:
        u = h.get("url", "")
        if u:
            by_domain[_domain(u)] = u

    toutiao = by_domain.get("www.toutiao.com", CANON_TOUTIAO_STEP4)
    if "zixun" in toutiao and CANON_TOUTIAO_STEP4 not in toutiao:
        # Prefer the cited Step-4 article over generic zixun hits
        toutiao_step4 = CANON_TOUTIAO_STEP4
    else:
        toutiao_step4 = toutiao
    bili = CANON_BILI_LADDER
    baike = CANON_BAIKE_AWE
    net163 = by_domain.get("www.163.com", CANON_NET163)
    zhihu = next((u for d, u in by_domain.items() if "zhihu.com" in d), None)

    rows: list[dict[str, Any]] = []

    # --- Pursuit of the Truth (求魔) steps 1-4 ---
    rows += [
        _row("Pursuit of the Truth", 1, "Qi Condensation", "凝气", bili, "zh"),
        _row("Pursuit of the Truth", 2, "Foundation Establishment", "筑基", bili, "zh"),
        _row("Pursuit of the Truth", 3, "Core Formation", "结丹", bili, "zh"),
        _row("Pursuit of the Truth", 4, "Boundless Dao", "灭生境", toutiao_step4, "zh"),
        _row("Pursuit of the Truth", 4, "Boundless Dao", "无涯境", zhihu or toutiao, "zh"),
        _row("Pursuit of the Truth", 4, "Boundless Dao", "灭生", net163, "zh"),
    ]

    # --- Renegade Immortal (仙逆) ---
    rows += [
        _row("Renegade Immortal", 1, "Qi Condensation", "凝气", bili, "zh"),
        _row("Renegade Immortal", 2, "Foundation Establishment", "筑基", bili, "zh"),
        _row("Renegade Immortal", 3, "Nascent Soul", "元婴", bili, "zh"),
        _row("Renegade Immortal", 4, "Heaven Trampling", "踏天境", toutiao_step4, "zh"),
        _row("Renegade Immortal", 4, "Heaven Trampling", "踏天", bili, "zh"),
    ]

    # --- I Shall Seal the Heavens ---
    rows += [
        _row("I Shall Seal the Heavens", 1, "Qi Condensation", "凝气", bili, "zh"),
        _row("I Shall Seal the Heavens", 2, "Foundation Establishment", "筑基", bili, "zh"),
        _row("I Shall Seal the Heavens", 3, "Spirit Severing", "斩灵", bili, "zh"),
        _row("I Shall Seal the Heavens", 4, "Daosource", "道源", toutiao_step4, "zh"),
        _row("I Shall Seal the Heavens", 4, "Transcendence", "超脱境", net163, "zh"),
    ]

    # --- A Will Eternal ---
    rows += [
        _row("A Will Eternal", 1, "Qi Condensation", "凝气", baike, "zh"),
        _row("A Will Eternal", 2, "Foundation Establishment", "筑基", baike, "zh"),
        _row("A Will Eternal", 3, "Immortal Ascension", "升仙", baike, "zh"),
        _row("A Will Eternal", 4, "Immortal Venerate", "仙尊", baike, "zh"),
        _row("A Will Eternal", 5, "Eternal", "永恒境", toutiao, "zh"),
        _row("A Will Eternal", 5, "Eternal", "永恒", baike, "zh"),
    ]

    # --- A World Worth Protecting (later novels: partial ladder) ---
    rows += [
        _row("A World Worth Protecting", 4, "Immortal Monarch", "仙尊", baike, "zh"),
        _row("A World Worth Protecting", 5, "Eternal", "永恒", toutiao, "zh"),
        _row("A World Worth Protecting", 6, "Source Realm", "源境", toutiao, "zh"),
        _row("A World Worth Protecting", 6, "Source", "源", net163, "zh"),
    ]

    # --- Beyond Time ---
    rows += [
        _row("Beyond Time", 5, "Eternal", "永恒", toutiao, "zh"),
        _row("Beyond Time", 6, "Source Realm", "源境", toutiao, "zh"),
        _row("Beyond Time", 7, "Huang Tian", "煌天境", toutiao, "zh"),
    ]

    for r in rows:
        if r["Realm_en"] == r["Protagonist"]:
            raise ValueError(f"Invalid row: Realm_en equals Protagonist ({r['Protagonist']})")

    return rows


def write_entities_csv(rows: list[dict[str, Any]], path: Path) -> int:
    import csv

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows({k: r[k] for k in CSV_FIELDS} for r in rows)
    return len(rows)
