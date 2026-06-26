"""Full project audit — non-empty results, API health, cache integrity."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", encoding="utf-8-sig")

from agents import detective, encounters  # noqa: E402
from agents.router import route_query  # noqa: E402
from agents.snapshot import apply_query_overlay  # noqa: E402
from orchestrator import load_demo_cache, run_pipeline  # noqa: E402

REQUIRED_CACHE_KEYS = (
    "naming_conflicts",
    "cross_novel_references",
    "plot_events",
    "timeline_paradoxes",
    "timeline_order_clashes",
    "protagonist_succession",
)

MIN_COUNTS = {
    "naming_conflicts": 1,
    "cross_novel_references": 1,
    "plot_events": 1,
    "timeline_paradoxes": 1,
    "timeline_order_clashes": 1,
    "protagonist_succession": 1,
}


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    print("=" * 60)
    print("PLOT HOLE DETECTIVE — FULL AUDIT")
    print("=" * 60)

    # 1. Cache
    print("\n[1] demo_cache.json")
    cache = load_demo_cache()
    inv = cache.get("investigation", {})
    if not inv:
        errors.append("demo_cache missing investigation")
    else:
        for key in REQUIRED_CACHE_KEYS:
            n = len(inv.get(key, []))
            need = MIN_COUNTS.get(key, 1)
            if n < need:
                errors.append(f"cache investigation.{key}={n} (need >={need})")
            else:
                print(f"  OK {key}: {n}")
        engine = inv.get("engine")
        print(f"  OK engine: {engine}")
        if engine != "prometheux":
            warnings.append(f"cache engine is {engine}, expected prometheux")

    if not cache.get("agents", {}).get("canon_keeper", {}).get("answer"):
        errors.append("cache canon_keeper answer empty")
    else:
        print("  OK canon_keeper answer present")

    if not cache.get("agent_steps"):
        warnings.append("cache agent_steps empty")
    else:
        failed = [s for s in cache["agent_steps"] if s.get("status") == "error"]
        if failed:
            errors.append(f"cache agent_steps has {len(failed)} error(s)")
        else:
            print(f"  OK agent_steps: {len(cache['agent_steps'])} all non-error")

    # 2. Live detective
    print("\n[2] Live Detective.investigate()")
    try:
        live = detective.investigate()
        for key in REQUIRED_CACHE_KEYS:
            n = len(live.get(key, []))
            need = MIN_COUNTS.get(key, 1)
            if n < need:
                errors.append(f"live investigation.{key}={n} (need >={need})")
            else:
                print(f"  OK {key}: {n}")
        print(f"  OK engine: {live.get('engine')}")
    except Exception as exc:
        errors.append(f"live investigate failed: {exc}")

    # 3. Encounters CSV
    print("\n[3] Encounters CSV")
    enc = encounters.analyze_encounters()
    for key in ("cross_novel_references", "plot_events", "timeline_paradoxes"):
        n = len(enc.get(key, []))
        if n == 0:
            errors.append(f"encounters.{key} empty")
        else:
            print(f"  OK {key}: {n}")

    # 4. Router presets
    print("\n[4] Query router")
    for label, q in [
        ("step4", "Step 4 cultivation names"),
        ("timeline", "publication order vs timeline"),
        ("encounters", "Su Ming Wang Lin connection"),
    ]:
        r = route_query(q)
        print(f"  OK {label}: focus={r['primary_focus']}")

    # 5. Record mode overlay
    print("\n[5] Record mode overlay")
    for q in ["Step 4 naming", "timeline paradox"]:
        o = apply_query_overlay(cache, q)
        if not o.get("summary"):
            errors.append(f"overlay summary empty for: {q}")
        else:
            print(f"  OK summary for '{q[:30]}'")

    # 6. Live pipeline smoke (optional heavy)
    print("\n[6] Live pipeline smoke")
    try:
        p = run_pipeline(query="Ergenverse Step 4 naming", use_live_fetch=True)
        for key in REQUIRED_CACHE_KEYS:
            n = len(p.get("investigation", {}).get(key, []))
            if n == 0:
                errors.append(f"live pipeline investigation.{key} empty")
            else:
                print(f"  OK pipeline.{key}: {n}")
        bad = [s for s in p.get("agent_steps", []) if s.get("status") == "error"]
        if bad:
            for s in bad:
                errors.append(f"pipeline {s['label']}: {s.get('error')}")
        else:
            print(f"  OK pipeline steps: {len(p.get('agent_steps', []))}")
    except Exception as exc:
        errors.append(f"live pipeline failed: {exc}")

    # 7. App import
    print("\n[7] App import")
    try:
        import app  # noqa: F401

        print("  OK app.py imports")
    except Exception as exc:
        errors.append(f"app import failed: {exc}")

    print("\n" + "=" * 60)
    if warnings:
        print("WARNINGS:")
        for w in warnings:
            print(f"  ⚠ {w}")
    if errors:
        print("ERRORS:")
        for e in errors:
            print(f"  ✗ {e}")
        print("\nAUDIT FAILED")
        return 1
    print("AUDIT PASSED — no empty critical results")
    return 0


if __name__ == "__main__":
    sys.exit(main())
