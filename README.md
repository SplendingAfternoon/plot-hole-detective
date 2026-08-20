# 🕵️‍♂️ Plot Hole Detective

> A multi-agent knowledge auditor built for the Multiagents Hackathon.

**Note:** This is an archived project. The original setup required proprietary API keys (Tavily, Senso, Prometheux) which have been deprecated, so it is presented here as an architectural reference.

Plot Hole Detective is an AI-powered investigatory tool designed to audit massive, complex fictional universes (specifically the "Ergenverse") for canon contradictions, timeline paradoxes, and plot holes. It parses vast amounts of lore and uses logical ontology to highlight inconsistencies across different books.

## 🧠 Architecture

The system utilizes a specialized, three-agent pipeline to process and evaluate lore:

- 🔍 **Archivist (Tavily):** Searches the web and retrieves raw source material.
- 📚 **CanonKeeper (Senso):** Grounds queries against a strict knowledge base to prevent hallucinations.
- 🕵️ **Detective (Prometheux):** Uses executable Vadalog rules to reason about contradictions, such as naming splits, order clashes, and protagonist handoffs.

## ✨ Features

- **Agent Pipeline Stepper:** Watch the agents hand off context in real-time.
- **Conspiracy Board UI:** Visualize the tangled timeline and character relationships.
- **Query Routing:** Automatically highlights the relevant knowledge panel for your paradox query.
- **Record Mode:** Cached architecture logic originally built for stable demo presentations.