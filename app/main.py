"""FastAPI application for NexusGraph AI."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .agents import NexusAgentWorkflow
from .engine import NexusGraphEngine
from .evaluation import evaluate
from .sample_data import SAMPLE_DOCUMENTS

app = FastAPI(
    title="NexusGraph AI",
    description="Inspectable GraphRAG retrieval with entity linking, graph expansion, citations, and traces.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = NexusGraphEngine()


def load_samples() -> None:
    engine.reset()
    for document in SAMPLE_DOCUMENTS:
        engine.ingest(document["title"], document["text"], source="sample")


load_samples()


class IngestRequest(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    text: str = Field(min_length=20, max_length=50_000)


class QueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1_000)
    top_k: int = Field(default=4, ge=1, le=10)


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    demo = Path(__file__).resolve().parent.parent / "docs" / "index.html"
    return FileResponse(demo)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "nexusgraph-ai", **engine.stats()}


@app.get("/documents")
def documents() -> dict:
    return {"documents": engine.documents, "stats": engine.stats()}


@app.get("/graph")
def graph(limit: int = 80) -> dict:
    return {**engine.graph(limit=max(1, min(limit, 150))), "stats": engine.stats()}


@app.post("/ingest", status_code=201)
def ingest(payload: IngestRequest) -> dict:
    try:
        document = engine.ingest(payload.title, payload.text)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"document": document, "stats": engine.stats()}


@app.post("/query")
def query(payload: QueryRequest) -> dict:
    try:
        return engine.query(payload.question, top_k=payload.top_k)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/agent/query")
def agent_query(payload: QueryRequest) -> dict:
    """Run Planner → Retriever → Verifier → Writer over GraphRAG evidence."""
    try:
        return NexusAgentWorkflow(engine).run(
            payload.question, top_k=payload.top_k
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/evaluate")
def evaluation() -> dict:
    """Run golden-question retrieval evaluation."""
    return evaluate(engine)


@app.post("/reset")
def reset() -> dict:
    load_samples()
    return {"status": "reset", "stats": engine.stats()}
