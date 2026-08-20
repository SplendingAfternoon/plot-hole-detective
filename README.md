# Plot Hole Detective (Technical Reference)

> A multi-agent orchestration pipeline designed for semantic knowledge auditing and contradiction detection within massive, unstructured text corpora.

**Note:** This repository serves as an archived architectural reference. It relies on deprecated proprietary endpoints (Tavily, Senso, Prometheux) and is preserved strictly for its system design and agent orchestration patterns.

## System Architecture

The pipeline implements a specialized, three-node agentic topology to process, ground, and evaluate narrative logic at scale:

### 1. Ingestion & Retrieval (Archivist Node)
- **Dynamic Corpus Crawling:** Utilizes Tavily to autonomously search, scrape, and extract unstructured lore and source material from the web.
- **Context Assembly:** Pre-processes unstructured HTML/text into contextually dense, token-optimized chunks for downstream grounding.

### 2. Semantic Grounding (CanonKeeper Node)
- **Knowledge Base Validation:** Routes extracted contexts through a Senso-backed vector index to prevent LLM hallucination and ensure strict adherence to established canonical constraints.
- **RAG Implementation:** Executes high-precision similarity searches against durable entity relationships to maintain state consistency across queries.

### 3. Deductive Reasoning Engine (Detective Node)
- **Ontological Logic:** Leverages Prometheux to map narrative events into strict ontological relationships.
- **Executable Vadalog Rules:** Compiles complex narrative dependencies (e.g., temporal order clashes, protagonist succession anomalies, naming splits) into executable logic rules.
- **Contradiction Resolution:** Audits the knowledge graph for topological paradoxes and outputs deterministic confidence intervals on perceived plot holes.

## State Management & Telemetry
- **Deterministic Pipeline Stepper:** Implements a state-machine architecture that exposes the inter-agent context handoffs in real-time, allowing engineers to debug the reasoning chain and memory injection steps.
- **Graph Visualization:** Maps tangled temporal constraints and entity relationships into a dynamic, force-directed conspiracy board UI for visual telemetry and debugging.