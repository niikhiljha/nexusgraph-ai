<p align="center">
  <img src="docs/assets/banner.svg" alt="NexusGraph: ask your documents" width="100%" />
</p>

<h1 align="center">NexusGraph</h1>

<p align="center">
  <b>Ask your documents a question and see the exact lines behind the answer.</b>
</p>

**Live demo:** https://nexusgraph-ai.vercel.app/

Imagine you have 50 pages of notes and you need one fact. You do not need to
read all of it. Ask the question here. It finds the right lines and shows you
where they came from.

No sign-up. Nothing to install. Some example documents are already loaded.
Tap "Try it in one click" and watch it answer a question. You can also add
your own notes and ask about those instead. Your documents stay in your
browser.

## Why I made this

Most tools that chat with your documents hide how they found the answer. When
the answer is wrong, you cannot tell what went wrong.

Here every step is shown in plain words:

1. It reads your question and picks out the words that matter.
2. It finds the names and ideas in your question.
3. It follows their links to related ideas.
4. It picks the documents that match best.
5. It writes the answer from those lines only. Then it shows them to you.

## What is in it

For anyone:

- Ask a question. Get an answer with the source lines right under it.
- A map of how the names and ideas in your documents connect. Tap any dot.
- Add your own notes or a text file. Remove them when you are done.
- Watch the four steps behind an answer. Plan first. Then find. Then check.
  Then write.
- A test page with four questions that have known right answers.

For developers:

- The same thing as a Python service built with FastAPI. Docs sit at `/docs`.
- Answers are taken from the documents. A model does not make them up.
- No AI key is needed. The matching runs on plain code. Results stay the
  same every time.
- Docker setup is included. Tests cover the core and the API.

## How it works

```mermaid
flowchart LR
    A[Documents] --> B[Split into pieces]
    B --> C[Find names and ideas]
    C --> D[(Map of links)]
    B --> E[Word index]
    Q[Question] --> F[Find names in the question]
    F --> D
    D --> G[Follow the links]
    E --> H[Rank the best lines]
    G --> H
    H --> I[Answer with sources]
    H --> J[Step by step trace]
```

## Run it on your own machine

```bash
git clone https://github.com/niikhiljha/nexusgraph-ai.git
cd nexusgraph-ai
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Open these in your browser:

- Demo page: <http://localhost:8000>
- API docs: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

### Ask a question through the API

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question":"How does GraphRAG use a Knowledge Graph for multi-hop retrieval?","top_k":4}'
```

### Watch the four steps

```bash
curl -X POST http://localhost:8000/agent/query \
  -H "Content-Type: application/json" \
  -d '{"question":"How can LangGraph and MCP build traceable agents?"}'
```

### Run the test questions

```bash
curl http://localhost:8000/evaluate
```

### Run it as an MCP server

```bash
pip install -e ".[mcp]"
python -m app.mcp_server
```

### Add a document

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
  app/
    agents.py        The four steps behind an answer
    engine.py        Name finding, the map and the matching
    evaluation.py    Test questions with known right answers
    main.py          FastAPI application
    mcp_server.py    Optional MCP tools for agents
    sample_data.py   Example documents
  docs/
    index.html       The live page. It runs fully in the browser.
    assets/          Project artwork
  tests/             Engine and API tests
  Dockerfile
  docker-compose.yml
  render.yaml
```

## Choices I made

### No AI model needed

The matching runs on plain code. Same question. Same answer. Every time. It
also costs nothing to run. A model could be added later to reword answers.
The sources would stay the same.

### The map is not decoration

The links on the map change which documents get picked. If two ideas show up
together often, a question about one also looks at the other.

### Sources first

Every line of an answer comes from a document you can see. If the answer
looks wrong, the steps under it show you where it went off track.

## Roadmap

- [ ] Add embedding search next to the word index
- [ ] Save the map in PostgreSQL or Amazon Neptune
- [x] Four step answer flow
- [x] MCP server with graph search
- [x] Test questions through the API
- [ ] A page to watch scores over time

## Author

**Nikhil Kumar Jha**, a software engineer. I build backend systems and data
systems. I also build AI products.

- GitHub: [@niikhiljha](https://github.com/niikhiljha)
- LinkedIn: [nikhil-jha-868379219](https://www.linkedin.com/in/nikhil-jha-868379219)

## License

MIT
