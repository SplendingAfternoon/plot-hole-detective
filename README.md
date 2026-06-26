# Plot Hole Detective

Multi-agent Ergenverse canon auditor for the Multiagents Hackathon.

**Stack:** Tavily (Archivist) → Senso (CanonKeeper) → Prometheux (Detective)

## What is Streamlit?

**Streamlit** turns a Python script into a **local web demo** in your browser.

```powershell
streamlit run app.py   # → http://localhost:8501
```

**Record mode** (default ON) loads `data/demo_cache.json` — safe for video. Uncheck for live Tavily + Senso + Prometheux.

Features: agent pipeline stepper, verdict banner, query routing (⭐ highlights relevant panel), conspiracy board.

## Setup

Copy `.env.example` to `.env` and add your own API keys (never commit `.env`):

```powershell
copy .env.example .env
```

Required keys: `SENSO_API_KEY`, `TAVILY_API_KEY`, `PMTX_TOKEN`. See `.env.example` for Prometheux project settings.

## Quick start

```powershell
cd C:\Users\katak\Projects\plot-hole-detective
pip install -r requirements.txt
python scripts/verify_setup.py
streamlit run app.py
```

## Prometheux

- **Project ID:** `261e793f6cb`
- **Concepts:** `naming_conflict`, `order_conflict`, `cross_source_conflict`, `causal_chain`
- **CSV:** `ergenverse_entities.csv` on Prometheux cloud disk (`disk/`) — connected via UI
- Detective calls `run_concept` then `fetch_results` for persisted cloud rows; local CSV is fallback only

## Demo video

See **`docs/VIDEO_SCRIPT.md`** for a 2-minute Devpost narration + checklist.

```powershell
python scripts/rehearse_demo.py
streamlit run app.py
```

1. Run `python scripts/prep_prometheux_demo.py` — refresh Prometheux concept tables
2. Present **Prometheux dashboard** first (`docs/PROMETHEUX_DASHBOARD.md`)
3. Optionally open Streamlit for Tavily → Senso → Prometheux pipeline

## Agents

| Agent | Sponsor | Role |
|-------|---------|------|
| Archivist | Tavily | Search + extract Er Gen sources |
| CanonKeeper | Senso | Grounded KB query |
| Detective | Prometheux | Ontology contradiction reasoning |

## Hackathon pitch (30s)

> 耳根 built one universe across six novels. Step 4 has three different names; publication order ≠ timeline order. Prometheux runs executable Vadalog rules on structured canon — naming splits, order clashes, and protagonist handoffs with auditable rows.
