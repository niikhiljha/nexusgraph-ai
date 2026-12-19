"""Golden-question evaluation for retrieval quality."""

from __future__ import annotations

from statistics import mean

from .engine import NexusGraphEngine

GOLDEN_QUESTIONS = [
    {
        "question": "How does GraphRAG use a Knowledge Graph for multi-hop retrieval?",
        "expected_titles": {"GraphRAG Architecture", "Hybrid Search"},
        "expected_entities": {"GraphRAG", "Knowledge Graph"},
    },
    {
        "question": "How can LangGraph and MCP build traceable multi-agent workflows?",
        "expected_titles": {
            "LangGraph Multi-Agent Workflows",
            "Model Context Protocol",
        },
        "expected_entities": {"LangGraph", "MCP"},
    },
    {
        "question": "How should a FastAPI AI service be deployed and monitored on AWS?",
        "expected_titles": {"Production FastAPI Services", "AWS Deployment Patterns"},
        "expected_entities": {"FastAPI", "AWS"},
    },
    {
        "question": "How do you evaluate RAG retrieval quality and citations?",
        "expected_titles": {"Retrieval Evaluation"},
        "expected_entities": {"RAG", "GraphRAG"},
    },
]


def evaluate(engine: NexusGraphEngine, top_k: int = 4) -> dict:
    cases = []
    for golden in GOLDEN_QUESTIONS:
        result = engine.query(golden["question"], top_k=top_k)
        titles = {item["title"] for item in result["evidence"]}
        entities = set(result["linked_entities"]) | set(result["expanded_entities"])
        title_recall = len(titles & golden["expected_titles"]) / len(
            golden["expected_titles"]
        )
        entity_recall = len(entities & golden["expected_entities"]) / len(
            golden["expected_entities"]
        )
        cases.append(
            {
                "question": golden["question"],
                "title_recall": round(title_recall, 3),
                "entity_recall": round(entity_recall, 3),
                "citation_count": len(result["citations"]),
                "confidence": result["confidence"],
                "latency_ms": result["latency_ms"],
                "evidence_titles": sorted(titles),
            }
        )

    return {
        "cases": cases,
        "summary": {
            "questions": len(cases),
            "mean_title_recall": round(mean(c["title_recall"] for c in cases), 3),
            "mean_entity_recall": round(mean(c["entity_recall"] for c in cases), 3),
            "mean_confidence": round(mean(c["confidence"] for c in cases), 3),
            "mean_latency_ms": round(mean(c["latency_ms"] for c in cases), 3),
            "citation_coverage": round(
                mean(1 if c["citation_count"] else 0 for c in cases), 3
            ),
        },
    }
