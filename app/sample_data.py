"""Interconnected sample corpus used by the API and live demo."""

SAMPLE_DOCUMENTS = [
    {
        "title": "GraphRAG Architecture",
        "text": (
            "GraphRAG combines a Knowledge Graph with Retrieval-Augmented Generation. "
            "Documents are chunked, entities and relationships are extracted, and each passage "
            "is linked to graph nodes. During retrieval, GraphRAG can move from a question entity "
            "to neighbouring concepts before ranking evidence, which helps with multi-hop questions "
            "that plain Vector Search often misses."
        ),
    },
    {
        "title": "LangGraph Multi-Agent Workflows",
        "text": (
            "LangGraph models an LLM application as a stateful graph of nodes and conditional edges. "
            "A planner agent can route work to retrieval, tool-use, verification, and synthesis agents. "
            "Because state transitions are explicit, LangGraph workflows are easier to trace, retry, "
            "and evaluate than a single unstructured prompt."
        ),
    },
    {
        "title": "Model Context Protocol",
        "text": (
            "The Model Context Protocol, or MCP, gives AI applications a standard way to discover "
            "tools, resources, and prompts exposed by external servers. An MCP server can safely "
            "connect an agent to databases, internal APIs, files, or a Knowledge Graph while keeping "
            "permissions and tool schemas explicit."
        ),
    },
    {
        "title": "Production FastAPI Services",
        "text": (
            "FastAPI is a Python framework for typed, asynchronous APIs with automatic OpenAPI docs. "
            "In production, FastAPI services commonly sit behind a load balancer, cache hot data in "
            "Redis, persist state in PostgreSQL, and emit structured logs and metrics. Docker makes "
            "the same service reproducible across local development, CI, and cloud deployment."
        ),
    },
    {
        "title": "AWS Deployment Patterns",
        "text": (
            "AWS provides several deployment paths for AI services. Containers can run on Kubernetes "
            "through Amazon EKS, files can live in S3, relational data can use RDS, and graph data "
            "can be stored in Amazon Neptune. CloudWatch centralises logs and alarms so latency, "
            "errors, and cost can be monitored after release."
        ),
    },
    {
        "title": "Retrieval Evaluation",
        "text": (
            "A RAG system should be evaluated on retrieval recall, answer groundedness, citation "
            "accuracy, latency, and failure cases. Golden questions expose whether GraphRAG found "
            "the right evidence before the LLM wrote the answer. Regression tests in GitHub Actions "
            "prevent ranking changes from silently reducing quality."
        ),
    },
    {
        "title": "Hybrid Search",
        "text": (
            "Hybrid Search combines lexical methods such as BM25 or TF-IDF with Vector Search and "
            "graph expansion. Lexical retrieval is precise for names, codes, and exact phrases. "
            "Vector Search captures semantic similarity, while a Knowledge Graph contributes "
            "relationship-aware evidence that neither method can see alone."
        ),
    },
    {
        "title": "Data Pipelines for AI",
        "text": (
            "Reliable AI products need idempotent ingestion pipelines that can reprocess documents "
            "without duplicating chunks or graph edges. Snowflake can hold analytical source data, "
            "while PostgreSQL stores operational metadata. Validation, lineage, retries, and "
            "dead-letter handling turn a demo pipeline into a production system."
        ),
    },
]
