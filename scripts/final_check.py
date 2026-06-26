"""
Final pre-demo checks: Senso embedded text, Prometheux, CSV, pipeline.

Senso cannot read hyperlinks — this script verifies answers come from
embedded chunks and flags thin/empty retrieval.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from agents import archivist, canon_keeper, detective, encounters, enrichment  # noqa: E402
from agents.detective import load_rows  # noqa: E402
from config import CSV_PATH, DEMO_CACHE_PATH  # noqa: E402

SENSO_PROBES = [
    (
        "Step 4 naming",
        "What are the Step 4 cultivation names for Wang Lin, Su Ming, and Meng Hao?",
        120,
        5,
    ),
    (
        "Luo Tian plot",
        "What did Meng Hao do to Luo Tian and how does it affect the Ergenverse?",
        100,
        4,
    ),
    (
        "Protagonist succession",
        "In timeline order, how do the Ergenverse protagonists from 求魔 through 光阴之外 succeed one another?",
        100,
        4,
    ),
    (
        "Cross-novel timeline",
        "How do Su Ming, Wang Lin, and Meng Hao connect across the timeline?",
        100,
        5,
    ),
    (
        "Later-era ladder",
        "How do cultivation steps extend in later Ergenverse novels after the core 五部曲 step-4 era?",
        80,
        3,
    ),
]


def _check_local_sources() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    for path in sorted((ROOT / "data" / "sources").glob("*.md")):
        text = path.read_text(encoding="utf-8").strip()
        if len(text) < 150:
            errors.append(f"thin local source: {path.name} ({len(text)} chars)")
        else:
            print(f"  OK local md: {path.name} ({len(text)} chars)")

    raw = ROOT / "data" / "sources" / "senso_raw_step4.json"
    if raw.exists():
        data = json.loads(raw.read_text(encoding="utf-8-sig"))
        tlen = len((data.get("text") or "").strip())
        if tlen < 150:
            errors.append(f"senso_raw_step4.json too short ({tlen} chars)")
        else:
            print(f"  OK senso_raw_step4.json ({tlen} chars embedded)")

    harvest = enrichment.load_harvest()
    rich = [h for h in harvest if h.get("content") and len(h["content"]) >= 150]
    thin = len(harvest) - len(rich)
    print(f"  harvest: {len(rich)} rich / {len(harvest)} total ({thin} thin skipped)")
    if len(rich) < 12:
        warnings.append(f"only {len(rich)} rich harvest hits — consider re-running enrich_all.py")

    archivist_docs = archivist.local_documents() + archivist.extract_documents()
    ok_docs, skip = canon_keeper._validate_embedded_docs(archivist_docs)  # noqa: SLF001
    print(f"  archivist ready: {len(ok_docs)} docs, {skip} thin skipped")
    if len(ok_docs) < 5:
        warnings.append("few archivist extract/local docs for Senso")

    return errors, warnings


def _check_senso() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    print("\n[Senso retrieval probes]")
    for label, question, min_answer, min_chunks in SENSO_PROBES:
        try:
            r = canon_keeper.query(question)
        except Exception as exc:
            errors.append(f"Senso probe '{label}' failed: {exc}")
            continue
        answer = (r.get("answer") or "").strip()
        chunks = r.get("results") or []
        titles = [c.get("title", "") for c in chunks[:3]]
        print(f"  {label}: answer={len(answer)} chars, chunks={len(chunks)}")
        if len(answer) < min_answer:
            errors.append(
                f"Senso '{label}' answer too short ({len(answer)} < {min_answer})"
            )
        if len(chunks) < min_chunks:
            warnings.append(
                f"Senso '{label}' only {len(chunks)} chunks (want >={min_chunks})"
            )
        if not titles:
            warnings.append(f"Senso '{label}' returned no chunk titles")
        else:
            print(f"    top chunks: {titles}")

    return errors, warnings


def _check_prometheux() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    print("\n[Prometheux + Detective]")
    try:
        inv = detective.investigate()
    except Exception as exc:
        errors.append(f"investigate() failed: {exc}")
        return errors, warnings

    engine = inv.get("engine")
    naming = len(inv.get("naming_conflicts", []))
    cross = len(inv.get("cross_source_conflicts", []))
    enc = len(inv.get("cross_novel_references", []))
    print(f"  engine={engine} naming={naming} cross_source={cross} cross_novel={enc}")

    if engine != "prometheux":
        warnings.append(f"engine is {engine} — cloud CSV may still be stale")
    if naming < 3:
        warnings.append(f"only {naming} naming conflicts from Prometheux")
    if enc < 3:
        errors.append(f"cross_novel_references={enc} (need >=3 from encounters CSV)")

    rows = load_rows()
    print(f"  local CSV rows: {len(rows)}")
    if len(rows) < 28:
        errors.append(f"CSV only {len(rows)} rows")

    return errors, warnings


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    print("=" * 60)
    print("FINAL CHECK — Plot Hole Detective")
    print("=" * 60)

    print("\n[1] Local embedded sources")
    e, w = _check_local_sources()
    errors.extend(e)
    warnings.extend(w)

    print("\n[2] Encounters CSV")
    enc = encounters.analyze_encounters()
    for key in ("cross_novel_references", "plot_events", "timeline_paradoxes", "protagonist_succession"):
        n = len(enc.get(key, []))
        status = "OK" if n else "FAIL"
        print(f"  {status} {key}: {n}")
        if n == 0:
            errors.append(f"encounters.{key} empty")

    e, w = _check_senso()
    errors.extend(e)
    warnings.extend(w)

    e, w = _check_prometheux()
    errors.extend(e)
    warnings.extend(w)

    print("\n[4] Demo cache")
    if DEMO_CACHE_PATH.exists():
        cache = json.loads(DEMO_CACHE_PATH.read_text(encoding="utf-8"))
        inv = cache.get("investigation", {})
        print(f"  cache engine={inv.get('engine')} (refresh with: python scripts/refresh_demo_cache.py)")
    else:
        warnings.append("demo_cache.json missing — record mode will run live pipeline")

    print("\n" + "=" * 60)
    if warnings:
        print("WARNINGS:")
        for x in warnings:
            print(f"  ! {x}")
    if errors:
        print("ERRORS:")
        for x in errors:
            print(f"  X {x}")
        print("\nFAILED — fix errors above")
        return 1
    print("PASSED — ready for demo")
    if warnings:
        print("(see warnings — optional improvements)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
