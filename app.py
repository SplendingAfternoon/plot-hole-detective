"""Plot Hole Detective — Streamlit UI."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

from agents.router import route_query
from agents.snapshot import apply_query_overlay
from orchestrator import load_demo_cache, run_pipeline

DEMO_QUERIES = {
    "Step 4 naming": "What are the Step 4 cultivation names across Er Gen novels?",
    "Cross-novel timeline": "How do Su Ming, Wang Lin, and Meng Hao connect across the Ergenverse timeline?",
    "Luo Tian plot event": "What did Meng Hao do to Luo Tian and how does it affect earlier novels?",
    "Timeline paradox": "Why is publication order different from the in-universe timeline?",
    "Protagonist succession": "How do the six Ergenverse protagonists succeed each other in timeline order?",
}

STATUS_ICON = {"ok": "✅", "error": "❌", "skipped": "⏭️"}


def _format_score(score: object) -> str:
    if score is None:
        return "n/a"
    try:
        return f"{float(score):.2f}"
    except (TypeError, ValueError):
        return "n/a"


def _render_stepper(steps: list[dict]) -> None:
    if not steps:
        return
    cols = st.columns(min(len(steps), 5))
    for col, step in zip(cols, steps):
        icon = STATUS_ICON.get(step.get("status", ""), "•")
        with col:
            st.markdown(f"**{icon} {step.get('label', '')}**")
            detail = step.get("detail") or step.get("error") or ""
            if detail:
                st.caption(detail[:120])
    errors = [s for s in steps if s.get("status") == "error" and s.get("error")]
    if errors:
        with st.expander("Agent errors"):
            for s in errors:
                st.error(f"{s.get('label')}: {s.get('error')}")


def _succession_edge(s: dict) -> tuple[str, str, str]:
    a = s.get("from_novel_en") or s.get("Novel_en") or ""
    b = s.get("to_novel_en") or s.get("Other_novel_en") or ""
    ti = s.get("from_timeline_index") or s.get("Timeline_index")
    oti = s.get("to_timeline_index") or s.get("Other_timeline_index")
    label = f"T{ti}→{oti}" if ti is not None and oti is not None else "succession"
    return a, b, label


def _build_graph(inv: dict, focus: dict) -> str:
    net = Network(height="520px", width="100%", bgcolor="#0e1117", font_color="#fafafa")
    net.barnes_hut(gravity=-6000, central_gravity=0.35)

    novels = set()
    for e in inv.get("cross_novel_references", []):
        novels.add(e.get("Novel_en", ""))
        if e.get("Other_novel_en"):
            novels.add(e["Other_novel_en"])
    for s in inv.get("protagonist_succession", []):
        a, b, _ = _succession_edge(s)
        novels.update({a, b})

    for novel in sorted(n for n in novels if n):
        net.add_node(novel, label=novel, color="#4a9eff", size=28)

    for e in inv.get("cross_novel_references", []):
        a, b = e.get("Novel_en"), e.get("Other_novel_en")
        if a and b:
            net.add_edge(
                a, b,
                title=e.get("Event_summary_en", ""),
                label=e.get("Event_type", "link")[:12],
                color="#ff6b6b",
                width=3 if focus.get("encounters") else 2,
            )

    for s in inv.get("protagonist_succession", []):
        a, b, label = _succession_edge(s)
        if a and b:
            net.add_edge(
                a, b,
                title="timeline succession",
                label=label,
                color="#51cf66",
                arrows="to",
                width=3 if focus.get("timeline") else 2,
            )

    if not novels:
        net.add_node("Ergenverse", label="Run agents", color="#666")

    graph_path = Path(__file__).resolve().parent / "data" / "graph.html"
    graph_path.parent.mkdir(parents=True, exist_ok=True)
    net.save_graph(str(graph_path))
    return graph_path.read_text(encoding="utf-8")


def _render_graph(html: str) -> None:
    components.html(html, height=530, scrolling=True)


st.set_page_config(page_title="Plot Hole Detective", page_icon="🔍", layout="wide")
st.title("🔍 Plot Hole Detective")
st.caption("Cross-novel timeline · plot events · Ergenverse — Tavily · Senso · Prometheux")

col1, col2 = st.columns([1, 2])
with col1:
    preset = st.selectbox("Investigation preset", list(DEMO_QUERIES.keys()))
    query = st.text_input("Query", DEMO_QUERIES[preset])
    record_mode = st.checkbox("Record mode (snapshot)", value=True)
    ingest = st.checkbox("Ingest sources into Senso (slow)", value=False)
    run = st.button("Run agents", type="primary")

with col2:
    st.markdown("**Pipeline:** Archivist → CanonKeeper → Detective")
    st.markdown(
        "Structured **encounter/plot rows** + **cultivation CSV** from cited sources. "
        "Senso answers in **English** from embedded text (not URLs)."
    )

if "pipeline_data" not in st.session_state:
    st.session_state.pipeline_data = None

if run:
    if record_mode:
        with st.spinner("Loading snapshot..."):
            st.session_state.pipeline_data = apply_query_overlay(load_demo_cache(), query)
    else:
        with st.spinner("Running agents..."):
            st.session_state.pipeline_data = run_pipeline(
                query=query, use_live_fetch=True, ingest_new_sources=ingest,
            )
elif st.session_state.pipeline_data is None and record_mode:
    with st.spinner("Loading snapshot..."):
        st.session_state.pipeline_data = apply_query_overlay(load_demo_cache(), query)

data = st.session_state.pipeline_data or {}
inv = data.get("investigation", {})
routing = data.get("routing", route_query(query))
focus = routing.get("highlight", {})
agents = data.get("agents", {})

if not data and not record_mode:
    st.warning("Click **Run agents** to start a live investigation.")
    st.stop()

st.subheader("Agent pipeline")
_render_stepper(data.get("agent_steps", []))

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Naming (step 4)", len(inv.get("naming_conflicts", [])))
m2.metric("Cross-novel links", len(inv.get("cross_novel_references", [])))
m3.metric("Plot events", len(inv.get("plot_events", [])))
m4.metric("Timeline paradoxes", len(inv.get("timeline_paradoxes", [])))
m5.metric("Engine", inv.get("engine", "n/a"))

step_errors = [s for s in data.get("agent_steps", []) if s.get("status") == "error"]
if step_errors:
    st.warning(f"{len(step_errors)} agent step(s) failed — partial results shown below.")

st.success(f"**Verdict** · `{routing.get('primary_focus', 'all')}` — {data.get('summary', '')}")

canon = agents.get("canon_keeper")
if canon:
    st.subheader("CanonKeeper (Senso)")
    st.markdown(canon.get("answer", "") or "_No answer returned._")
    with st.expander("Senso source chunks"):
        for s in canon.get("sources", []):
            st.caption(f"{s.get('title')} (score {_format_score(s.get('score'))})")

st.subheader("Universe map")
_render_graph(_build_graph(inv, focus))

c1, c2 = st.columns(2)
with c1:
    st.subheader("Cross-novel references")
    st.json(inv.get("cross_novel_references", []))
    st.subheader("Plot events")
    st.json(inv.get("plot_events", []))
with c2:
    st.subheader("Timeline paradoxes")
    st.json(inv.get("timeline_paradoxes", []))
    st.subheader("Protagonist succession")
    st.json(inv.get("protagonist_succession", []))

with st.expander("Step 4 naming & cross-source (secondary)"):
    st.json({
        "naming_conflicts": inv.get("naming_conflicts", []),
        "cross_source_conflicts": inv.get("cross_source_conflicts", []),
        "timeline_order_clashes": inv.get("timeline_order_clashes", []),
    })

with st.expander("Full JSON"):
    st.code(json.dumps(data, ensure_ascii=False, indent=2), language="json")
