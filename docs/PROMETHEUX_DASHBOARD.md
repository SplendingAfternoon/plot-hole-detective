# Prometheux dashboard — Zoom walkthrough (no deck)

**Project:** Plot Hole Detective — Ergenverse Canon Graph  
**ID:** `261e793f6cb`  
**Data:** `disk/ergenverse_entities_2.csv` (29 rows, 12 columns)

Open the project in Prometheux **before** you share screen. Run each concept once so result tables are warm (Concepts → Run / refresh).

---

## What to show (in this order)

| # | Concept | What it proves | Rows (typical) | Columns to point at |
|---|---------|----------------|----------------|---------------------|
| 1 | **naming_conflict** | Same cultivation **step**, different **realm name** per novel | ~17 | `step`, `novel_1`, `realm_in_novel_1`, `novel_2`, `realm_in_novel_2` |
| 2 | **order_conflict** | **Publication order ≠ timeline order** (仙逆 published first, 求魔 is earlier in-universe) | 2 | `novel_en`, `protagonist`, `pub_index`, `timeline_index` |
| 3 | **causal_chain** | **Protagonist / era handoffs** across the six-novel chain | 5 | `from_novel_en`, `from_protagonist`, `to_novel_en`, `to_protagonist` |
| 4 | **cross_source_conflict** | Same step, different names — confirmed across **independent sources** | ~17 | `cultivation_step`, `novel_1`, `realm_name_in_novel_1`, `novel_2`, `realm_name_in_novel_2` |
**Skip on screen:** `fan_mislabel_detected` (legacy) and **`data_quality`** (flags missing chapter numbers — we intentionally leave `Chapter` blank; we are not scraping full novels).

---

## 30-second opening (while on project home)

> This is an **executable ontology** over Er Gen’s shared universe — six xianxia novels, one cultivation ladder.  
> The CSV is structured canon facts. Vadalog concepts return **rows you can audit**, not chat prose.  
> Step 4 alone has three names: Boundless Dao, Heaven Trampling, Daosource.

---

## Per-concept one-liners

**naming_conflict**  
> “At step 4, 求魔 says 灭生境, 仙逆 says 踏天, 封天 says 道源 — same tier, three labels.”

**order_conflict**  
> “王林’s book shipped first; 苏铭’s story is earlier in the timeline. Pub index and timeline index disagree.”

**causal_chain**  
> “Su Ming → Wang Lin → Meng Hao → later eras — the universe’s protagonist succession as logic, not fan essay.”

**cross_source_conflict**  
> “Naming splits hold when we require two source-backed rows — not one wiki paragraph.”

---

## If a table looks empty

1. Click **Run** on that concept (engine may have been busy).  
2. Confirm data source shows `ergenverse_entities_2.csv` on disk.  
3. From repo: `python scripts/prep_prometheux_demo.py` — prints live row counts.

API CSV upload often fails (HTTP 500); **manual disk upload** in the UI is the supported path. Local repo file:

`data/upload_to_prometheux/ergenverse_entities_2.csv`

---

## Paste into Prometheux assistant (optional)

Use this in the in-app chat if you want cleaner labels before presenting:

```
Presentation mode for project 261e793f6cb:

1. Show concepts in this order only: naming_conflict, order_conflict, causal_chain, cross_source_conflict, data_quality.
2. Hide or collapse fan_mislabel_detected from the main view — not used in our demo.
3. For each concept table, use short column headers humans can read in a Zoom share:
   - naming_conflict: Step | Novel A | Realm A | Novel B | Realm B
   - order_conflict: Novel | Protagonist | Published # | Timeline # | Source
   - causal_chain: From novel | From MC | To novel | To MC | Source
4. Confirm ergenverse_entities_2.csv on disk has 29 data rows (not 37).
5. Re-run all five demo concepts and persist results.
```

I cannot control Prometheux UI layout from our Python repo — only project metadata and concept runs via SDK. The assistant + manual run above is the cleanest path.
