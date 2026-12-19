"""Deterministic GraphRAG engine.

NexusGraph deliberately keeps the retrieval core dependency-light and fully
inspectable: lexical TF-IDF finds candidate passages, entity linking anchors
the question in a knowledge graph, graph expansion discovers connected
evidence, and an extractive composer answers only from retrieved sentences.
An LLM can be layered on top later without changing the retrieval contract.
"""

from __future__ import annotations

import math
import re
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import combinations
from typing import Iterable

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9+#.-]{1,}")
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
CAPITALIZED_RE = re.compile(
    r"\b(?:[A-Z][a-zA-Z0-9+#.-]+)(?:\s+(?:[A-Z][a-zA-Z0-9+#.-]+|of|for|and)){0,3}\b"
)

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how",
    "in", "into", "is", "it", "of", "on", "or", "that", "the", "their",
    "this", "to", "what", "when", "where", "which", "who", "why", "with",
    "does", "do", "can", "should", "would", "about", "between", "using",
    "used", "use", "than", "then", "there", "these", "those", "over",
}

KNOWN_ENTITIES = {
    "amazon eks", "aws", "bm25", "cloudwatch", "docker", "fastapi",
    "github actions", "graph rag",
    "graphrag", "knowledge graph", "kubernetes", "langchain", "langgraph",
    "llm", "mcp", "model context protocol", "neptune", "postgresql",
    "python", "rag", "redis", "retrieval augmented generation", "snowflake",
    "spring boot", "tf-idf", "vector database", "vector search",
}

DISPLAY_NAMES = {
    "amazon eks": "Amazon EKS", "aws": "AWS", "bm25": "BM25",
    "cloudwatch": "CloudWatch", "docker": "Docker", "fastapi": "FastAPI",
    "github actions": "GitHub Actions", "graph rag": "GraphRAG",
    "graphrag": "GraphRAG", "knowledge graph": "Knowledge Graph",
    "kubernetes": "Kubernetes", "langchain": "LangChain",
    "langgraph": "LangGraph", "llm": "LLM", "mcp": "MCP",
    "model context protocol": "Model Context Protocol",
    "neptune": "Amazon Neptune", "postgresql": "PostgreSQL",
    "python": "Python", "rag": "RAG", "redis": "Redis",
    "retrieval augmented generation": "Retrieval-Augmented Generation",
    "snowflake": "Snowflake", "spring boot": "Spring Boot",
    "tf-idf": "TF-IDF", "vector database": "Vector Database",
    "vector search": "Vector Search",
}


def tokenize(text: str) -> list[str]:
    return [
        token.lower().strip(".-")
        for token in TOKEN_RE.findall(text)
        if token.lower().strip(".-") not in STOPWORDS
        and len(token.strip(".-")) > 1
    ]


def normalize_entity(entity: str) -> str:
    return re.sub(r"\s+", " ", entity.strip(" .,:;()[]{}")).lower()


def display_entity(entity: str) -> str:
    return DISPLAY_NAMES.get(entity, entity.title())


def extract_entities(text: str) -> list[str]:
    """Extract known technical entities plus salient capitalized phrases."""
    lowered = text.lower()
    found: list[str] = []

    for entity in sorted(KNOWN_ENTITIES, key=len, reverse=True):
        if re.search(rf"(?<![a-z0-9]){re.escape(entity)}(?![a-z0-9])", lowered):
            found.append(entity)

    for match in CAPITALIZED_RE.findall(text):
        entity = normalize_entity(match)
        entity = re.sub(r"^(?:a|an|the)\s+", "", entity)
        # Sentence-initial ordinary words create noisy one-token entities.
        if len(entity.split()) == 1 and entity not in KNOWN_ENTITIES:
            continue
        if (
            entity in STOPWORDS
            or len(entity) < 3
            or "." in entity
            or " and " in entity
        ):
            continue
        if entity not in found:
            found.append(entity)

    # Prefer specific multi-word entities over their fragments.
    specific = [e for e in found if " " in e]
    return [
        entity for entity in found
        if entity in specific
        or entity in KNOWN_ENTITIES
        or not any(entity != other and entity in other.split() for other in specific)
    ][:24]


def split_chunks(text: str, max_chars: int = 620) -> list[str]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    for paragraph in paragraphs or [text.strip()]:
        current = ""
        for sentence in SENTENCE_RE.split(paragraph):
            sentence = sentence.strip()
            if not sentence:
                continue
            if current and len(current) + len(sentence) + 1 > max_chars:
                chunks.append(current)
                current = sentence
            else:
                current = f"{current} {sentence}".strip()
        if current:
            chunks.append(current)
    return chunks


@dataclass
class Chunk:
    id: int
    title: str
    text: str
    entities: list[str]
    term_counts: Counter[str] = field(repr=False)

    def public(self, score: float | None = None) -> dict:
        payload = {
            "id": self.id,
            "title": self.title,
            "text": self.text,
            "entities": [display_entity(entity) for entity in self.entities],
        }
        if score is not None:
            payload["score"] = round(score, 4)
        return payload


class NexusGraphEngine:
    def __init__(self) -> None:
        self.chunks: list[Chunk] = []
        self.documents: list[dict] = []
        self.entity_chunks: dict[str, set[int]] = defaultdict(set)
        self.edges: dict[tuple[str, str], int] = Counter()
        self.document_frequency: Counter[str] = Counter()
        self.query_count = 0

    def reset(self) -> None:
        self.__init__()

    def ingest(self, title: str, text: str, source: str = "user") -> dict:
        title = title.strip() or "Untitled document"
        pieces = split_chunks(text)
        if not pieces:
            raise ValueError("Document text is empty")

        document_id = len(self.documents) + 1
        chunk_ids: list[int] = []
        all_entities: set[str] = set()

        for piece in pieces:
            title_entities = [
                entity for entity in extract_entities(title)
                if entity in KNOWN_ENTITIES
            ]
            entities = list(
                dict.fromkeys(title_entities + extract_entities(piece))
            )
            chunk = Chunk(
                id=len(self.chunks) + 1,
                title=title,
                text=piece,
                entities=entities,
                term_counts=Counter(tokenize(f"{title} {piece}")),
            )
            self.chunks.append(chunk)
            chunk_ids.append(chunk.id)
            all_entities.update(entities)
            for term in chunk.term_counts:
                self.document_frequency[term] += 1
            for entity in entities:
                self.entity_chunks[entity].add(chunk.id)
            for left, right in combinations(sorted(set(entities)), 2):
                self.edges[(left, right)] += 1

        document = {
            "id": document_id,
            "title": title,
            "source": source,
            "chunk_ids": chunk_ids,
            "entities": [display_entity(entity) for entity in sorted(all_entities)],
        }
        self.documents.append(document)
        return document

    def _idf(self, term: str) -> float:
        total = max(len(self.chunks), 1)
        return math.log((total + 1) / (self.document_frequency[term] + 1)) + 1

    def _lexical_scores(self, query_terms: Iterable[str]) -> dict[int, float]:
        terms = Counter(query_terms)
        scores: dict[int, float] = defaultdict(float)
        for chunk in self.chunks:
            length_norm = math.sqrt(sum(v * v for v in chunk.term_counts.values())) or 1
            for term, query_weight in terms.items():
                if term in chunk.term_counts:
                    tf = 1 + math.log(chunk.term_counts[term])
                    scores[chunk.id] += query_weight * tf * self._idf(term) / length_norm
        return dict(scores)

    def _neighbors(self, entity: str) -> list[tuple[str, int]]:
        neighbors: list[tuple[str, int]] = []
        for (left, right), weight in self.edges.items():
            if left == entity:
                neighbors.append((right, weight))
            elif right == entity:
                neighbors.append((left, weight))
        return sorted(neighbors, key=lambda item: (-item[1], item[0]))

    def query(self, question: str, top_k: int = 4) -> dict:
        started = time.perf_counter()
        if not self.chunks:
            raise ValueError("No documents have been ingested yet")
        if not question.strip():
            raise ValueError("Question is empty")

        self.query_count += 1
        query_terms = tokenize(question)
        linked_entities = [
            entity for entity in extract_entities(question)
            if entity in self.entity_chunks
        ]
        scores = self._lexical_scores(query_terms)
        trace = [
            {
                "step": "Query understanding",
                "detail": f"Extracted {len(query_terms)} retrieval terms.",
            },
            {
                "step": "Entity linking",
                "detail": (
                    "Linked " + ", ".join(display_entity(e) for e in linked_entities)
                    if linked_entities else "No known graph entity was linked."
                ),
            },
        ]

        expanded_entities: list[str] = []
        for entity in linked_entities:
            for chunk_id in self.entity_chunks[entity]:
                scores[chunk_id] = scores.get(chunk_id, 0) + 0.85
            for neighbor, weight in self._neighbors(entity)[:8]:
                expanded_entities.append(neighbor)
                bonus = min(0.12 + weight * 0.035, 0.42)
                for chunk_id in self.entity_chunks[neighbor]:
                    scores[chunk_id] = scores.get(chunk_id, 0) + bonus

        trace.append(
            {
                "step": "Graph expansion",
                "detail": (
                    "Expanded through "
                    + ", ".join(display_entity(e) for e in dict.fromkeys(expanded_entities[:8]))
                    if expanded_entities else "No graph neighbours were available."
                ),
            }
        )

        ranked_ids = sorted(scores, key=lambda cid: (-scores[cid], cid))[:top_k]
        if not ranked_ids:
            ranked_ids = [self.chunks[0].id]
            scores[ranked_ids[0]] = 0.0

        by_id = {chunk.id: chunk for chunk in self.chunks}
        evidence = [by_id[chunk_id] for chunk_id in ranked_ids]
        answer, citations = self._compose_answer(question, query_terms, evidence)
        max_score = max(scores[chunk_id] for chunk_id in ranked_ids)
        confidence = round(min(0.98, 0.42 + max_score / (max_score + 2.4)), 3)
        latency_ms = round((time.perf_counter() - started) * 1000, 2)

        trace.extend(
            [
                {
                    "step": "Hybrid reranking",
                    "detail": f"Ranked {len(scores)} candidate chunks with TF-IDF + graph evidence.",
                },
                {
                    "step": "Grounded composition",
                    "detail": f"Built the answer from {len(citations)} cited passages only.",
                },
            ]
        )

        return {
            "question": question,
            "answer": answer,
            "confidence": confidence,
            "latency_ms": latency_ms,
            "linked_entities": [display_entity(e) for e in linked_entities],
            "expanded_entities": [
                display_entity(e) for e in dict.fromkeys(expanded_entities)
            ][:12],
            "evidence": [
                chunk.public(scores[chunk.id]) for chunk in evidence
            ],
            "citations": citations,
            "trace": trace,
        }

    def _compose_answer(
        self, question: str, query_terms: list[str], evidence: list[Chunk]
    ) -> tuple[str, list[dict]]:
        query_set = set(query_terms)
        selected: list[tuple[float, int, str, Chunk]] = []
        for rank, chunk in enumerate(evidence):
            for sentence in SENTENCE_RE.split(chunk.text):
                sentence = sentence.strip()
                if len(sentence) < 35:
                    continue
                overlap = len(query_set.intersection(tokenize(sentence)))
                entity_bonus = sum(
                    1 for entity in chunk.entities if entity in question.lower()
                )
                score = overlap * 2 + entity_bonus - rank * 0.35
                selected.append((score, -rank, sentence, chunk))

        selected.sort(key=lambda item: (-item[0], item[1]))
        chosen: list[tuple[str, Chunk]] = []
        seen: set[str] = set()
        for _, _, sentence, chunk in selected:
            key = sentence.lower()[:90]
            if key in seen:
                continue
            seen.add(key)
            chosen.append((sentence, chunk))
            if len(chosen) == 3:
                break

        if not chosen and evidence:
            chosen = [(evidence[0].text, evidence[0])]

        citations = []
        answer_parts = []
        for index, (sentence, chunk) in enumerate(chosen, start=1):
            answer_parts.append(f"{sentence} [{index}]")
            citations.append(
                {"index": index, "chunk_id": chunk.id, "title": chunk.title}
            )
        return " ".join(answer_parts), citations

    def graph(self, limit: int = 80) -> dict:
        ranked_entities = sorted(
            self.entity_chunks,
            key=lambda entity: (-len(self.entity_chunks[entity]), entity),
        )[:limit]
        allowed = set(ranked_entities)
        nodes = [
            {
                "id": entity,
                "label": display_entity(entity),
                "weight": len(self.entity_chunks[entity]),
            }
            for entity in ranked_entities
        ]
        edges = [
            {"source": left, "target": right, "weight": weight}
            for (left, right), weight in sorted(
                self.edges.items(), key=lambda item: -item[1]
            )
            if left in allowed and right in allowed
        ][:180]
        return {"nodes": nodes, "edges": edges}

    def stats(self) -> dict:
        return {
            "documents": len(self.documents),
            "chunks": len(self.chunks),
            "entities": len(self.entity_chunks),
            "relationships": len(self.edges),
            "queries": self.query_count,
        }
