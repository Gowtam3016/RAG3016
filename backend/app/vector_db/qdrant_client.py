"""
Qdrant Cloud client: dense search + snapshot metadata filtering.

Collection schema:
  vector: voyage-large-2 embedding (dim=1536)
  payload: chunk_id, text, source, snapshot_date, document_type,
           product_category, product_name, url, last_scraped, features

Run `python -m app.ingestion.seed_qdrant` once to populate the collection
from the bundled NI/Endaq product set (replace with real Firecrawl output
when the scraper is wired up).
"""
from functools import lru_cache
from typing import List, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels
from app.core.config import settings

COLLECTION_NAME = "ni_endaq_products"
VECTOR_SIZE = 1536


@lru_cache(maxsize=1)
def get_client() -> QdrantClient:
    if not settings.QDRANT_URL:
        raise RuntimeError("QDRANT_URL is not set. Add it to backend/.env to use real Qdrant.")
    return QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY or None)


def ensure_collection() -> None:
    client = get_client()
    existing = [c.name for c in client.get_collections().collections]
    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=qmodels.VectorParams(size=VECTOR_SIZE, distance=qmodels.Distance.COSINE),
        )


def upsert_points(points: List[qmodels.PointStruct]) -> None:
    ensure_collection()
    get_client().upsert(collection_name=COLLECTION_NAME, points=points)


def search(
    query_vector: List[float],
    snapshot_date: Optional[str] = None,
    top_k: int = 20,
) -> List[qmodels.ScoredPoint]:
    ensure_collection()
    query_filter = None
    if snapshot_date:
        query_filter = qmodels.Filter(
            must=[qmodels.FieldCondition(
                key="snapshot_date", match=qmodels.MatchValue(value=snapshot_date)
            )]
        )
    return get_client().search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        query_filter=query_filter,
        limit=top_k,
        with_payload=True,
    )
