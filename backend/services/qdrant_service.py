from __future__ import annotations

import os
from typing import List, Dict, Any

from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

QDRANT_URL = os.getenv('QDRANT_URL', 'http://localhost:6333')
QDRANT_API_KEY = os.getenv('QDRANT_API_KEY', None)


def _client() -> QdrantClient:
    return QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)


def ensure_collection(name: str, vector_size: int = 384, distance: str = 'Cosine') -> None:
    client = _client()
    if not client.get_collection(name, with_schema=False):
        client.recreate_collection(
            collection_name=name,
            vectors_config=qmodels.VectorParams(size=vector_size, distance=qmodels.Distance(distance)),
        )


def upsert_vectors(collection_name: str, points: List[Dict[str, Any]]) -> None:
    """Points: list of {"id": str|int, "vector": list[float], "payload": {}}"""
    client = _client()
    client.upsert(collection_name=collection_name, points=[qmodels.PointStruct(id=p['id'], vector=p['vector'], payload=p.get('payload')) for p in points])


def search_vectors(collection_name: str, vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
    client = _client()
    res = client.search(collection_name=collection_name, query_vector=vector, limit=top_k)
    out = []
    for hit in res:
        out.append({'id': hit.id, 'score': hit.score, 'payload': hit.payload})
    return out
