"""
Retrieval layer.

USE_MOCK_VECTOR_DB=True (default): runs a lightweight TF-style keyword/overlap
scorer over the mock knowledge base — no external services required.

To go live:
  1. Implement app/vector_db/qdrant_client.py (dense search + metadata filter
     on snapshot_date, using Voyage embeddings for the query vector).
  2. Implement a cross-encoder reranker (e.g. sentence-transformers
     cross-encoder/ms-marco-MiniLM) in place of `_rerank`.
  3. Flip USE_MOCK_VECTOR_DB to False and route retrieve() to the real client.
"""
import re
from typing import List
from app.core.config import settings
from app.models.schemas import RetrievedChunk, DocumentMetadata
from app.vector_db.mock_knowledge_base import get_all_products


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _score(query_tokens: List[str], doc_text: str, doc_features: List[str]) -> float:
    doc_tokens = set(_tokenize(doc_text))
    feature_tokens = set(_tokenize(" ".join(doc_features)))
    overlap = sum(1 for t in query_tokens if t in doc_tokens)
    feature_overlap = sum(1 for t in query_tokens if t in feature_tokens)
    # weight feature-tag matches higher (proxy for dense semantic match)
    raw = overlap + 2 * feature_overlap
    denom = max(len(query_tokens), 1)
    return min(raw / denom, 1.0)


def retrieve(query: str, top_k: int = None) -> List[RetrievedChunk]:
    """Hybrid (keyword + tagged-feature) retrieval over the snapshot."""
    top_k = top_k or settings.RETRIEVAL_TOP_K
    query_tokens = _tokenize(query)
    products = get_all_products()

    scored = []
    for p in products:
        s = _score(query_tokens, p["text"], p["features"])
        if s > 0:
            scored.append((s, p))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:top_k]

    chunks = []
    for score, p in top:
        chunks.append(RetrievedChunk(
            chunk_id=p["chunk_id"],
            text=p["text"],
            score=round(score, 4),
            metadata=DocumentMetadata(
                source=p["source"],
                snapshot_date=p["snapshot_date"],
                document_type=p["doc_type"],
                product_category=p["category"],
                product_name=p["product_name"],
                url=p["url"],
                last_scraped=p["last_scraped"],
            ),
        ))
    return chunks


def rerank(chunks: List[RetrievedChunk], query: str, top_k: int = None) -> List[RetrievedChunk]:
    """
    Placeholder cross-encoder rerank. Currently re-scores using a slightly
    stricter overlap metric as a stand-in for a real cross-encoder.
    Swap in sentence-transformers CrossEncoder here for production.
    """
    top_k = top_k or settings.RERANK_TOP_K
    query_tokens = set(_tokenize(query))

    def rerank_score(c: RetrievedChunk) -> float:
        text_tokens = set(_tokenize(c.text))
        jaccard = len(query_tokens & text_tokens) / max(len(query_tokens | text_tokens), 1)
        return 0.6 * c.score + 0.4 * jaccard

    reranked = sorted(chunks, key=rerank_score, reverse=True)
    return reranked[:top_k]
