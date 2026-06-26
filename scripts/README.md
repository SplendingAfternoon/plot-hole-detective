# Scripts guide

## Which file goes to Prometheux?

**Send this file:** `data/upload_to_prometheux/ergenverse_entities_2.csv`  
(same as `data/ergenverse_entities_2.csv` — 29 curated rows)

Prometheux path: `disk/project_261e793f6cb/ergenverse_entities_2.csv`

The sync script API error is **normal** — use manual upload in Prometheux UI/chat.

---

Run **in this order**:

## 1. `python scripts/enrich_all.py`
- Tavily harvest + CSV build + Senso refresh

## 2. `python scripts/regenerate_csv.py` (CSV only, no Tavily)
- Rebuilds entity CSV from `latest_harvest.json` + curated ladder

## 3. `python scripts/senso_refresh.py` (optional re-run Senso only)
- Re-ingests CSV rows + harvest as **embedded text** (Senso cannot read hyperlinks)

## 4. `python scripts/sync_prometheux_csv.py`
- Copies CSV to `data/upload_to_prometheux/` and prints upload instructions

## 5. `python scripts/final_check.py`
- Senso embedded-text probes + Prometheux + CSV audit before demo

## 6. `streamlit run app.py`
