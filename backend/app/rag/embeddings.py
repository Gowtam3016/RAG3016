"""
Ollama embeddings wrapper.

Used by app/vector_db/qdrant_client.py to embed both the ingested
documents and incoming queries using Ollama embeddings.
"""

from functools import lru_cache
from typing import List
import ollama

MODEL = "nomic-embed-text"


@lru_cache(maxsize=1)
def _client():
    return ollama.Client(host="http://localhost:11434")


def embed_documents(texts: List[str]) -> List[List[float]]:
    embeddings = []

    for text in texts:
        response = _client().embeddings(
            model=MODEL,
            prompt=text
        )
        embeddings.append(response["embedding"])

    return embeddings


def embed_query(text: str) -> List[float]:
    response = _client().embeddings(
        model=MODEL,
        prompt=text
    )

    return response["embedding"]