# 🕵️‍♂️ Plot Hole Detective

> A multi-agent knowledge auditor built for the Multiagents Hackathon.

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
- **Record Mode:** Cache results locally for stable demo presentations.

## 🚀 Quick Start

1. Clone the repository and install dependencies:
   ```bash
   git clone https://github.com/SplendidAfternoon/plot-hole-detective.git
   cd plot-hole-detective
   pip install -r requirements.txt
   ```

2. Copy the example environment variables and add your API keys (Tavily, Senso, Prometheux):
   ```bash
   cp .env.example .env
   ```

3. Run the setup verification and launch the Streamlit frontend:
   ```bash
   python scripts/verify_setup.py
   streamlit run app.py
   ```
   *The app will be available locally at `http://localhost:8501`*