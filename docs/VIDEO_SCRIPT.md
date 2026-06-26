# Plot Hole Detective — Zoom screen share (Prometheux dashboard primary)

**Primary screen:** Prometheux project `261e793f6cb` — see **`docs/PROMETHEUX_DASHBOARD.md`**  
**Optional:** Streamlit `app.py` for the three-agent pipeline story

---

## Before you present

```powershell
python scripts/prep_prometheux_demo.py   # refresh concept runs + row counts
python scripts/verify_setup.py         # Tavily · Senso · Prometheux
```

Share Prometheux first. Walk concepts 1→4 from the dashboard guide. Streamlit only if you have time.

---

## Opening (30 sec)

> 耳根 wrote six novels in one universe — the Ergenverse.  
> Step 4 has **three different names** across books. Publication order ≠ timeline order.  
> We built **Plot Hole Detective** — Tavily finds sources, Senso grounds canon, Prometheux runs Vadalog rules.

---

## Three agents (30 sec)

| Agent | Sponsor | Say |
|-------|---------|-----|
| **Archivist** | Tavily | Searches Chinese + English Er Gen sources live |
| **CanonKeeper** | Senso | Answers from embedded KB text (not URLs) |
| **Detective** | Prometheux | `naming_conflict`, `order_conflict`, `cross_source_conflict`, `causal_chain` on cloud CSV |

Point at **engine=prometheux** and metrics row.

---

## Prometheux dashboard beats (main demo)

1. **naming_conflict** — Step 4: Boundless Dao / Heaven Trampling / Daosource (three names, one tier)  
2. **order_conflict** — 仙逆 published first; 求魔 is earlier in-universe  
3. **causal_chain** — Su Ming → Wang Lin → Meng Hao → later eras (six-novel chain)  
4. **cross_source_conflict** — same splits, backed by multiple source rows  

Skip **fan_mislabel_detected** on screen.

---

## Prometheux (15 sec)

> Project **261e793f6cb** — 29-row CSV on cloud disk. Executable rules, not chat guesses.

---

## Close

> One universe, six books, three sponsor APIs. Plot holes are **detectable contradictions** with sources.

## One-liner

> *Ergenverse Step 4 has three names; our Tavily–Senso–Prometheux pipeline maps naming splits, timeline paradoxes, and cross-novel plot links.*
