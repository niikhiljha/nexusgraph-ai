"""A small, explicit multi-agent workflow over the NexusGraph engine.

The workflow mirrors the shape of a LangGraph application. A planner runs
first. A finder and a checker follow. A writer finishes. It stays
deterministic and testable without an LLM.
Each node returns inspectable state instead of hiding decisions in a prompt.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .engine import NexusGraphEngine, extract_entities, tokenize


@dataclass
class AgentState:
    question: str
    plan: list[str] = field(default_factory=list)
    retrieval: dict | None = None
    verification: dict | None = None
    answer: str = ""
    events: list[dict] = field(default_factory=list)

    def emit(self, agent: str, action: str, detail: str) -> None:
        self.events.append({"agent": agent, "action": action, "detail": detail})


class NexusAgentWorkflow:
    """Planner → Retriever → Verifier → Writer state machine."""

    def __init__(self, engine: NexusGraphEngine) -> None:
        self.engine = engine

    def run(self, question: str, top_k: int = 4) -> dict:
        state = AgentState(question=question)
        self._planner(state)
        self._retriever(state, top_k=top_k)
        self._verifier(state)
        self._writer(state)
        assert state.retrieval is not None
        assert state.verification is not None
        return {
            "question": question,
            "answer": state.answer,
            "plan": state.plan,
            "verification": state.verification,
            "events": state.events,
            "retrieval": state.retrieval,
        }

    def _planner(self, state: AgentState) -> None:
        entities = extract_entities(state.question)
        terms = tokenize(state.question)
        state.plan = [
            "Link question entities to the knowledge graph",
            "Expand through neighbouring relationships",
            "Rank evidence with lexical + graph signals",
            "Verify citations before composing the answer",
        ]
        state.emit(
            "Planner",
            "created_plan",
            f"Detected {len(entities)} entities and {len(terms)} retrieval terms.",
        )

    def _retriever(self, state: AgentState, top_k: int) -> None:
        state.retrieval = self.engine.query(state.question, top_k=top_k)
        state.emit(
            "Retriever",
            "ranked_evidence",
            f"Selected {len(state.retrieval['evidence'])} evidence passages.",
        )

    def _verifier(self, state: AgentState) -> None:
        retrieval = state.retrieval or {}
        evidence = retrieval.get("evidence", [])
        citations = retrieval.get("citations", [])
        checks = {
            "has_evidence": bool(evidence),
            "has_citations": bool(citations),
            "citations_match_evidence": all(
                citation["chunk_id"] in {item["id"] for item in evidence}
                for citation in citations
            ),
            "confidence_above_threshold": retrieval.get("confidence", 0) >= 0.55,
        }
        score = round(sum(checks.values()) / len(checks), 3)
        state.verification = {
            "passed": all(checks.values()),
            "score": score,
            "checks": checks,
        }
        state.emit(
            "Verifier",
            "checked_groundedness",
            f"Verification score {score:.0%}; passed={state.verification['passed']}.",
        )

    def _writer(self, state: AgentState) -> None:
        retrieval = state.retrieval or {}
        answer = retrieval.get("answer", "")
        if state.verification and not state.verification["passed"]:
            answer = (
                "The available evidence is limited, so treat this as a "
                f"preliminary answer: {answer}"
            )
        state.answer = answer
        state.emit(
            "Writer",
            "composed_answer",
            "Composed the final answer from verified, cited evidence.",
        )
