from fastapi.testclient import TestClient

from app.agents import NexusAgentWorkflow
from app.engine import NexusGraphEngine
from app.evaluation import evaluate
from app.main import app
from app.sample_data import SAMPLE_DOCUMENTS

client = TestClient(app)


def build_engine() -> NexusGraphEngine:
    engine = NexusGraphEngine()
    for document in SAMPLE_DOCUMENTS:
        engine.ingest(document["title"], document["text"], source="sample")
    return engine


def test_agent_workflow_emits_all_agent_events() -> None:
    result = NexusAgentWorkflow(build_engine()).run(
        "How can LangGraph and MCP build traceable multi-agent workflows?"
    )
    assert [event["agent"] for event in result["events"]] == [
        "Planner",
        "Retriever",
        "Verifier",
        "Writer",
    ]
    assert result["verification"]["passed"] is True
    assert result["answer"]


def test_golden_evaluation_has_strong_recall_and_citations() -> None:
    result = evaluate(build_engine())
    summary = result["summary"]
    assert summary["questions"] == 4
    assert summary["mean_title_recall"] >= 0.75
    assert summary["mean_entity_recall"] >= 0.75
    assert summary["citation_coverage"] == 1.0


def test_agent_and_evaluation_api() -> None:
    client.post("/reset")
    agent = client.post(
        "/agent/query",
        json={"question": "Why combine GraphRAG with hybrid search?"},
    )
    assert agent.status_code == 200
    assert agent.json()["verification"]["passed"] is True

    evaluation = client.get("/evaluate")
    assert evaluation.status_code == 200
    assert evaluation.json()["summary"]["citation_coverage"] == 1.0
