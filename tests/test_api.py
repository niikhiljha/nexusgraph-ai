from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_and_graph() -> None:
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["documents"] >= 8

    graph = client.get("/graph")
    assert graph.status_code == 200
    assert graph.json()["nodes"]
    assert graph.json()["edges"]


def test_query_endpoint() -> None:
    response = client.post(
        "/query",
        json={"question": "Why combine GraphRAG with hybrid search?", "top_k": 3},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["answer"]
    assert len(payload["evidence"]) == 3
    assert payload["trace"]


def test_ingest_then_query() -> None:
    client.post("/reset")
    ingest = client.post(
        "/ingest",
        json={
            "title": "Kubernetes Notes",
            "text": "Kubernetes schedules Docker containers and restarts failed FastAPI pods automatically.",
        },
    )
    assert ingest.status_code == 201

    response = client.post(
        "/query", json={"question": "What does Kubernetes restart automatically?"}
    )
    assert response.status_code == 200
    assert "Kubernetes" in response.json()["linked_entities"]
