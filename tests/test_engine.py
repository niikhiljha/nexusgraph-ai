from app.engine import NexusGraphEngine, extract_entities
from app.sample_data import SAMPLE_DOCUMENTS


def build_engine() -> NexusGraphEngine:
    engine = NexusGraphEngine()
    for document in SAMPLE_DOCUMENTS:
        engine.ingest(document["title"], document["text"], source="sample")
    return engine


def test_entity_extraction_finds_technical_entities() -> None:
    entities = extract_entities("GraphRAG uses LangGraph, MCP, FastAPI, and AWS.")
    assert {"graphrag", "langgraph", "mcp", "fastapi", "aws"}.issubset(entities)


def test_query_returns_cited_grounded_answer_and_trace() -> None:
    result = build_engine().query(
        "How does GraphRAG use a Knowledge Graph for multi-hop retrieval?"
    )
    assert result["answer"]
    assert result["citations"]
    assert result["evidence"]
    assert "GraphRAG" in result["linked_entities"]
    assert [step["step"] for step in result["trace"]][-1] == "Grounded composition"
    assert 0 < result["confidence"] <= 0.98


def test_ingest_updates_graph_and_stats() -> None:
    engine = build_engine()
    before = engine.stats()
    engine.ingest(
        "Redis Caching",
        "Redis caches FastAPI responses and reduces database latency for Python services.",
    )
    after = engine.stats()
    assert after["documents"] == before["documents"] + 1
    assert after["chunks"] > before["chunks"]
    assert any(node["label"] == "Redis" for node in engine.graph()["nodes"])


def test_graph_edges_reference_known_nodes() -> None:
    graph = build_engine().graph()
    node_ids = {node["id"] for node in graph["nodes"]}
    assert graph["edges"]
    assert all(
        edge["source"] in node_ids and edge["target"] in node_ids
        for edge in graph["edges"]
    )
