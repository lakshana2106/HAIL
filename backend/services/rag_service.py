from __future__ import annotations

from typing import List, Dict, Any

from backend.services.embedding_service import embed_text
from backend.services.qdrant_service import search_vectors
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.document import DocumentChunk


async def rag_query(db: AsyncSession, query: str, top_k: int = 5) -> Dict[str, Any]:
    emb = embed_text(query)
    hits = search_vectors('documents', emb, top_k=top_k)
    results = []
    # fetch metadata from Postgres
    for h in hits:
        qid = h['id']
        q = select(DocumentChunk).where(DocumentChunk.qdrant_id == qid)
        res = await db.execute(q)
        chunk = res.scalar_one_or_none()
        if chunk:
            results.append({'id': str(chunk.id), 'text': chunk.text, 'score': h['score'], 'document_id': str(chunk.document_id)})

    return {'query': query, 'results': results}
