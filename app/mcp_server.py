"""Optional MCP server exposing NexusGraph as agent tools.

Install the extra and run:
    pip install -e ".[mcp]"
    python -m app.mcp_server
"""

from __future__ import annotations

from .engine import NexusGraphEngine
from .sample_data import SAMPLE_DOCUMENTS

engine = NexusGraphEngine()
for document in SAMPLE_DOCUMENTS:
    engine.ingest(document["title"], document["text"], source="sample")


def build_server():
    try:
        from fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(
            'FastMCP is not installed. Run: pip install -e ".[mcp]"'
        ) from exc

    mcp = FastMCP("NexusGraph AI")

    @mcp.tool()
    def search_graph(question: str, top_k: int = 4) -> dict:
        """Answer a question with cited GraphRAG evidence and a retrieval trace."""
        return engine.query(question, top_k=top_k)

    @mcp.tool()
    def graph_stats() -> dict:
        """Return document, chunk, entity, relationship, and query counts."""
        return engine.stats()

    @mcp.tool()
    def ingest_document(title: str, text: str) -> dict:
        """Add a document to the in-memory knowledge graph."""
        return engine.ingest(title, text, source="mcp")

    @mcp.tool()
    def knowledge_graph(limit: int = 80) -> dict:
        """Return graph nodes and weighted relationships."""
        return engine.graph(limit=limit)

    return mcp


def main() -> None:  # pragma: no cover - manual server entry point
    build_server().run()


if __name__ == "__main__":  # pragma: no cover
    main()
