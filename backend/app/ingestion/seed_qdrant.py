"""
One-off ingestion script: embeds the bundled NI/Endaq product set with
Voyage AI and upserts into Qdrant Cloud under the current snapshot date.

Usage:
    cd backend && python -m app.ingestion.seed_qdrant

Swap `get_all_products()` for real Firecrawl-scraped + chunked documents
when the scraper is implemented — the upsert shape stays identical.
"""
import uuid
from qdrant_client.http import models as qmodels
from app.core.config import settings
from app.rag.embeddings import embed_documents
from app.vector_db.qdrant_client import upsert_points, ensure_collection
from app.vector_db.mock_knowledge_base import get_all_products


def run():
    products = get_all_products()
    print(f"Embedding {len(products)} documents with voyage-large-2...")
    texts = [p["text"] for p in products]
    vectors = embed_documents(texts)

    points = []
    for p, vec in zip(products, vectors):
        points.append(qmodels.PointStruct(
            id=str(uuid.uuid4()),
            vector=vec,
            payload={
                "chunk_id": p["chunk_id"],
                "text": p["text"],
                "source": p["source"],
                "snapshot_date": p["snapshot_date"],
                "document_type": p["doc_type"],
                "product_category": p["category"],
                "product_name": p["product_name"],
                "url": p["url"],
                "last_scraped": p["last_scraped"],
                "features": p["features"],
            },
        ))

    print("Ensuring Qdrant collection exists...")
    ensure_collection()
    print(f"Upserting {len(points)} points into Qdrant...")
    upsert_points(points)
    print(f"Done. Snapshot: {settings.CURRENT_SNAPSHOT_DATE}")


if __name__ == "__main__":
    run()
