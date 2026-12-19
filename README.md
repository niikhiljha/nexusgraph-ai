<p align="center">
  <img src="docs/assets/banner.svg" alt="NexusGraph AI — GraphRAG Intelligence Lab" width="100%" />
</p>

<h1 align="center">NexusGraph AI</h1>

<p align="center">
  <b>Ask the graph. See the evidence.</b><br />
  An inspectable GraphRAG system with entity linking, graph expansion, hybrid reranking,
  cited answers, and a complete retrieval trace.
</p>

<p align="center">
  <a href="https://nexusgraph-ai.vercel.app/"><img alt="Live demo" src="https://img.shields.io/badge/Live-Demo-34d399?style=for-the-badge" /></a>
  <a href="https://github.com/niikhiljha/nexusgraph-ai/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/niikhiljha/nexusgraph-ai/actions/workflows/ci.yml/badge.svg" /></a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-typed%20API-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img alt="Docker" src="https://img.shields.io/badge/Docker-ready-2496ED?style=flat-square&logo=docker&logoColor=white" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" />
</p>

## Live demo

**[Open NexusGraph AI →](https://nexusgraph-ai.vercel.app/)**

NexusGraph Studio is a complete browser workspace with no API key required:
ask cited questions, explore and zoom the graph, ingest or upload documents,
run the four-agent verification workflow, evaluate retrieval quality, and
export answers, corpora and evaluation results. It is fully responsive and
saves your workspace documents in the browser.

## Why this project exists

Most RAG demos hide retrieval behind a chat box. When the answer is wrong, you
cannot tell whether chunking, entity recognition, ranking, or generation failed.

NexusGraph makes every stage observable:

1. **Query understanding** extracts retrieval terms.
2. **Entity linking** anchors the question to known graph nodes.
3. **Graph expansion** discovers connected concepts and passages.
4. **Hybrid reranking** combines TF-IDF relevance with graph evidence.
5. **Grounded composition** answers only from selected sentences and cites them.
6. **Retrieval trace** explains the full path from question to answer.

## Highlights

- Five-part product workspace: Ask, Graph Explorer, Documents, Agents and Evaluation
- Interactive knowledge graph with node inspection, pan, zoom and label controls
- Deterministic, dependency-light GraphRAG retrieval core
- Document ingestion, text/Markdown upload, deletion, persistence and JSON export
- Animated Planner → Retriever → Verifier → Writer workflow with real outputs
- Golden-question evaluation dashboard with recall, citation and latency metrics
- Typed FastAPI service with OpenAPI documentation
- Health, graph, document, ingestion, query, and reset endpoints
- Extractive answers with citations instead of unsupported generation
- Confidence, latency, evidence scores, and step-by-step traces
- Docker and Docker Compose deployment
- GitHub Actions CI plus automatic GitHub Pages deployment
- Pytest coverage for the engine and API

## Architecture

```mermaid
flowchart LR
    A[Documents] --> B[Chunking]
    B --> C[Entity extraction]
    C --> D[(Knowledge graph)]
    B --> E[TF-IDF index]
    Q[Question] --> F[Entity linking]
    F --> D
    D --> G[Graph expansion]
    E --> H[Hybrid reranking]
    G --> H
    H --> I[Cited answer]
    H --> J[Retrieval trace]
```

## Run the API locally

```bash
git clone https://github.com/niikhiljha/nexusgraph-ai.git
cd nexusgraph-ai
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Open:

- Demo UI: <http://localhost:8000>
- OpenAPI docs: <http://localhost:8000/docs>
- Health: <http://localhost:8000/health>

### Query the API

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question":"How does GraphRAG use a Knowledge Graph for multi-hop retrieval?","top_k":4}'
```

### Run the multi-agent workflow

```bash
curl -X POST http://localhost:8000/agent/query \
  -H "Content-Type: application/json" \
  -d '{"question":"How can LangGraph and MCP build traceable agents?"}'
```

### Evaluate retrieval quality

```bash
curl http://localhost:8000/evaluate
```

### Run as an MCP server

```bash
pip install -e ".[mcp]"
python -m app.mcp_server
```

### Ingest a document

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Redis Caching",
    "text": "Redis caches FastAPI responses and reduces database latency for Python services."
  }'
```

## Run with Docker

```bash
docker compose up --build
```

Then open <http://localhost:8000>.

## Test

```bash
pytest -q
```

## Project structure

```text
nexusgraph-ai/
├── app/
│   ├── agents.py        # Planner → Retriever → Verifier → Writer workflow
│   ├── engine.py        # Entity extraction, graph, retrieval, citations
│   ├── evaluation.py    # Golden-question retrieval evaluation
│   ├── main.py          # FastAPI application
│   ├── mcp_server.py    # Optional MCP tools for agents
│   └── sample_data.py   # Interconnected demo corpus
├── docs/
│   ├── index.html       # Live interactive GraphRAG lab
│   └── assets/          # Project artwork
├── tests/               # Engine and API tests
├── .github/workflows/   # CI and GitHub Pages deployment
├── Dockerfile
├── docker-compose.yml
└── render.yaml
```

## Design decisions

### Deterministic retrieval first

The core does not require an LLM or embedding provider. That makes behaviour
reproducible, testable, and cheap to run. An LLM synthesis layer can be added
behind the same evidence-and-citation contract.

### Graph evidence, not graph decoration

Entities are not only drawn on screen. Linked entities and their neighbours
change candidate scores, so relationship structure directly affects retrieval.

### Citations as a product feature

Every answer sentence is selected from retrieved evidence and paired with its
source passage. The trace makes ranking failures debuggable.

## Roadmap

- [ ] Pluggable embedding retrieval alongside TF-IDF
- [ ] Persistent graph storage with PostgreSQL / Amazon Neptune adapters
- [x] Planner, retriever, verifier, and writer agent workflow
- [x] MCP server exposing graph search as a tool
- [x] Golden-question evaluation API
- [ ] Visual evaluation dashboard
- [ ] Streaming answer synthesis with citation validation

## Author

**Nikhil Kumar Jha** — Software Engineer building backend, data, and GenAI systems.

- GitHub: [@niikhiljha](https://github.com/niikhiljha)
- LinkedIn: [nikhil-jha-868379219](https://www.linkedin.com/in/nikhil-jha-868379219)

## License

MIT
