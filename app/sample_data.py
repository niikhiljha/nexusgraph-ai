"""Example documents used by the API and the live page."""

SAMPLE_DOCUMENTS = [
    {
        "title": "GraphRAG Architecture",
        "text": (
            "GraphRAG combines a Knowledge Graph with Retrieval-Augmented Generation. "
            "Documents are split into pieces. Names and links are pulled out of each piece. "
            "Each piece is then tied to the map. During retrieval, GraphRAG can move from a "
            "question entity to neighbouring concepts before ranking evidence. This helps with "
            "multi-hop questions that plain Vector Search often misses."
        ),
    },
    {
        "title": "LangGraph Multi-Agent Workflows",
        "text": (
            "LangGraph models an LLM application as a stateful graph of nodes and conditional edges. "
            "A planner can send work to a finder and then to a checker. A writer finishes the job. "
            "Each step is written down. That makes the whole flow easy to trace and test."
        ),
    },
    {
        "title": "Model Context Protocol",
        "text": (
            "The Model Context Protocol is called MCP for short. It gives AI apps one standard "
            "way to find tools on other servers. An MCP server can connect an agent to a database "
            "or a Knowledge Graph. Permissions stay clear at every step."
        ),
    },
    {
        "title": "Production FastAPI Services",
        "text": (
            "FastAPI is a Python framework for typed, asynchronous APIs with automatic OpenAPI docs. "
            "In production the service sits behind a load balancer. Redis caches the hot data. "
            "PostgreSQL stores the state. Logs and metrics show how it is doing. Docker keeps "
            "the setup the same on every machine."
        ),
    },
    {
        "title": "AWS Deployment Patterns",
        "text": (
            "AWS provides several deployment paths for AI services. Containers can run on "
            "Kubernetes through Amazon EKS. Files can live in S3. Relational data can use RDS. "
            "Graph data can sit in Amazon Neptune. CloudWatch holds the logs and alarms after release."
        ),
    },
    {
        "title": "Retrieval Evaluation",
        "text": (
            "A RAG system needs testing. Check whether it finds the right lines. Check whether "
            "the answer stays true to those lines. Check how fast it replies. Golden questions "
            "expose whether GraphRAG found the right evidence before the LLM wrote the answer. "
            "Regression tests in GitHub Actions prevent ranking changes from silently reducing quality."
        ),
    },
    {
        "title": "Hybrid Search",
        "text": (
            "Hybrid Search combines lexical methods such as BM25 or TF-IDF with Vector Search and "
            "graph expansion. Word matching is precise for names and exact phrases. "
            "Vector Search captures semantic similarity, while a Knowledge Graph contributes "
            "relationship-aware evidence that neither method can see alone."
        ),
    },
    {
        "title": "Data Pipelines for AI",
        "text": (
            "Reliable AI products need idempotent ingestion pipelines that can reprocess documents "
            "without duplicating chunks or graph edges. Snowflake can hold analytical source data, "
            "while PostgreSQL stores operational metadata. Checks and retries turn a demo pipeline "
            "into a production system."
        ),
    },
]
