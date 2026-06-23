"""
Local Retrieval Layer.

Completely local.
No Qdrant.
No VoyageAI.
No external APIs.
"""

import re
from typing import List

from app.core.config import settings
from app.models.schemas import (
    RetrievedChunk,
    DocumentMetadata
)

from app.vector_db.mock_knowledge_base import (
    get_all_products
)


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _score(
        query_tokens: List[str],
        doc_text: str,
        doc_features: List[str]
) -> float:

    doc_tokens = set(_tokenize(doc_text))

    feature_tokens = set(
        _tokenize(" ".join(doc_features))
    )

    overlap = sum(
        1 for t in query_tokens
        if t in doc_tokens
    )

    feature_overlap = sum(
        1 for t in query_tokens
        if t in feature_tokens
    )

    raw = overlap + (2 * feature_overlap)

    denom = max(len(query_tokens), 1)

    return min(raw / denom, 1.0)


def retrieve(
        query: str,
        top_k: int = None
) -> List[RetrievedChunk]:

    top_k = top_k or settings.RETRIEVAL_TOP_K

    query_tokens = _tokenize(query)

    products = get_all_products()

    scored = []

    for p in products:

        score = _score(
            query_tokens,
            p["text"],
            p["features"]
        )

        if score > 0:
            scored.append((score, p))

    scored.sort(
        key=lambda x: x[0],
        reverse=True
    )

    top = scored[:top_k]

    chunks = []

    for score, p in top:

        chunks.append(
            RetrievedChunk(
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
                )
            )
        )

    return chunks


def rerank(
        chunks: List[RetrievedChunk],
        query: str,
        top_k: int = None
) -> List[RetrievedChunk]:

    top_k = top_k or settings.RERANK_TOP_K

    query_tokens = set(_tokenize(query))

    def rerank_score(chunk):

        text_tokens = set(_tokenize(chunk.text))

        jaccard = len(
            query_tokens & text_tokens
        ) / max(
            len(query_tokens | text_tokens),
            1
        )

        return 0.6 * chunk.score + 0.4 * jaccard

    reranked = sorted(
        chunks,
        key=rerank_score,
        reverse=True
    )

    return reranked[:top_k]