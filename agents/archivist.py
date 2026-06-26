"""Agent 1: Archivist — Tavily web search and document collection."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from tavily import TavilyClient

from config import EXTRACT_URLS, ROOT, TAVILY_API_KEY

SOURCES_DIR = ROOT / "data" / "sources"
MIN_SNIPPET_LEN = 150

CHINESE_SEARCH_QUERIES = [
    "耳根宇宙 五部曲 时间线 王林 苏铭 孟浩",
    "耳根 仙逆 求魔 封天 一念永恒 境界对照",
    "孟浩 斩 罗天 耳根宇宙",
    "白小纯 永恒境 第五步 耳根",
    "王林 苏铭 求魔 仙逆 关系 时间线",
    "site:bilibili.com 耳根 五部曲 境界",
    "site:163.com 耳根 五部曲 穿插",
]

ENGLISH_SEARCH_QUERIES = [
    "Ergenverse cultivation step 4 Daosource Heaven Trampling Boundless Dao",
    "Er Gen universe Wang Lin Su Ming Meng Hao timeline connection",
    "Ergenverse Luo Tian curse Meng Hao",
    "site:vsbattles.com Ergenverse protagonist timeline",
]

# Domains where Tavily extract usually works (vs Toutiao/Zhihu/Tieba).
EXTRACTABLE_DOMAINS = (
    "vsbattles.fandom.com",
    "vsbattles.com",
    "bilibili.com",
    "163.com",
    "chinawriter.com.cn",
    "baike.baidu.com",
    "novelupdatesforum.com",
    "reddit.com",
    "sohu.com",
)

RELEVANCE_KEYS = (
    "ergen",
    "er gen",
    "耳根",
    "仙逆",
    "求魔",
    "封天",
    "一念永恒",
    "三寸人间",
    "光阴之外",
    "vsbattles",
    "cultivation_(er_gen)",
    "罗天",
    "ergenverse",
    "bai xiaochun",
    "白小纯",
    "王林",
    "孟浩",
    "苏铭",
    "王宝乐",
    "徐青",
)


def _client() -> TavilyClient:
    return TavilyClient(api_key=TAVILY_API_KEY)


def search(query: str, max_results: int = 5) -> dict[str, Any]:
    return _client().search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
    )


def extract(urls: list[str]) -> dict[str, Any]:
    return _client().extract(urls=urls)


def _is_ergenverse_hit(hit: dict[str, Any]) -> bool:
    blob = " ".join(
        [hit.get("url", ""), hit.get("title", ""), hit.get("content", "")]
    ).lower()
    return any(k in blob for k in RELEVANCE_KEYS)


def _is_extractable_url(url: str) -> bool:
    host = urlparse(url).netloc.lower()
    return any(d in host for d in EXTRACTABLE_DOMAINS)


def _doc_from_hit(hit: dict[str, Any], prefix: str = "ergenverse") -> dict[str, str] | None:
    content = (hit.get("content") or hit.get("raw_content") or "").strip()
    if len(content) < MIN_SNIPPET_LEN:
        return None
    url = hit.get("url", "")
    title = (hit.get("title") or url or "source").strip()
    safe_title = title[:80].replace("/", "-")
    return {
        "title": f"{prefix}-{safe_title}",
        "text": f"Source: {url}\n\n{content}"[:12000],
        "url": url,
    }


def local_documents() -> list[dict[str, str]]:
    docs: list[dict[str, str]] = []
    for path in sorted(SOURCES_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8").strip()
        if text:
            docs.append(
                {
                    "title": f"ergenverse-{path.stem}",
                    "text": text[:12000],
                    "url": f"file://{path.name}",
                }
            )
    return docs


def search_documents(
    queries: list[str] | None = None,
    max_results: int = 5,
) -> list[dict[str, str]]:
    queries = queries or (CHINESE_SEARCH_QUERIES + ENGLISH_SEARCH_QUERIES)
    seen_urls: set[str] = set()
    docs: list[dict[str, str]] = []

    for query in queries:
        resp = search(query, max_results=max_results)
        for hit in resp.get("results", []):
            if not _is_ergenverse_hit(hit):
                continue
            url = hit.get("url", "")
            if url and url in seen_urls:
                continue
            doc = _doc_from_hit(hit)
            if not doc:
                continue
            if url:
                seen_urls.add(url)
            docs.append(doc)
    return docs


def extract_documents(urls: list[str] | None = None) -> list[dict[str, str]]:
    """Tavily extract on Chinese-friendly domains; skip blocked sites."""
    urls = urls or list(EXTRACT_URLS)
    extractable = [u for u in urls if _is_extractable_url(u)]
    docs: list[dict[str, str]] = []
    if not extractable:
        return docs
    try:
        extracted = extract(extractable)
        for item in extracted.get("results", []):
            doc = _doc_from_hit(item)
            if doc:
                docs.append(doc)
    except Exception:
        pass
    return docs


def collect_documents_for_ingest() -> list[dict[str, str]]:
    by_url: dict[str, dict[str, str]] = {}
    for doc in local_documents() + search_documents() + extract_documents():
        key = doc.get("url") or doc["title"]
        if key not in by_url or len(doc["text"]) > len(by_url[key]["text"]):
            by_url[key] = doc
    return list(by_url.values())


def live_search(query: str, max_results: int = 5) -> dict[str, Any]:
    zh = search(f"{query} 耳根宇宙 时间线 人物", max_results=max_results)
    en = search(
        f"Ergenverse Er Gen {query} timeline character connection",
        max_results=max_results,
    )
    seen: set[str] = set()
    merged: list[dict[str, Any]] = []
    for hit in zh.get("results", []) + en.get("results", []):
        if not _is_ergenverse_hit(hit):
            continue
        url = hit.get("url", "")
        if url and url in seen:
            continue
        if url:
            seen.add(url)
        merged.append(hit)
    return {"results": merged[:max_results], "query": query}
