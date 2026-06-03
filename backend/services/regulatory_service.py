from __future__ import annotations

import logging
from typing import List, Dict, Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.services.embedding_service import embed_text
from backend.services.qdrant_service import search_vectors
from backend.models.regulatory import RegulatoryAnalysis
from backend.models.document import DocumentChunk
from backend.services.gemini_service import generate_regulatory_analysis

logger = logging.getLogger(__name__)


async def retrieve_context(db: AsyncSession, query: Optional[str] = None, document_id: Optional[str] = None, top_k: int = 8) -> List[Dict[str, Any]]:
    """Retrieve top-k chunks from Qdrant for a query or a document id.

    Returns list of dicts with keys: chunk_id, text, score, document_id
    """
    if document_id and not query:
        # fetch chunks for the document and return top by chunk_index
        q = select(DocumentChunk).where(DocumentChunk.document_id == document_id).order_by(DocumentChunk.chunk_index)
        res = await db.execute(q)
        chunks = res.scalars().all()
        return [{'chunk_id': str(c.id), 'text': c.text, 'score': None, 'document_id': str(c.document_id)} for c in chunks[:top_k]]

    if not query:
        raise ValueError('query or document_id required')

    emb = embed_text(query)
    hits = search_vectors('documents', emb, top_k=top_k)
    out = []
    for h in hits:
        qid = h['id']
        q = select(DocumentChunk).where(DocumentChunk.qdrant_id == qid)
        res = await db.execute(q)
        chunk = res.scalar_one_or_none()
        if chunk:
            out.append({'chunk_id': str(chunk.id), 'text': chunk.text, 'score': h.get('score'), 'document_id': str(chunk.document_id)})
    return out


async def analyze(db: AsyncSession, query: Optional[str] = None, document_id: Optional[str] = None) -> Dict[str, Any]:
    ctx = await retrieve_context(db, query=query, document_id=document_id)
    texts = [c['text'] for c in ctx]
    analysis = generate_regulatory_analysis(texts, query or document_id or 'Regulatory Analysis')

    # persist analysis
    ra = RegulatoryAnalysis(
        document_id=document_id,
        title=analysis.get('title') or (query or 'Regulatory Analysis'),
        summary=analysis.get('summary'),
        impact_analysis=analysis.get('impact_analysis'),
        affected_areas=analysis.get('affected_areas'),
        compliance_risks=analysis.get('compliance_risks'),
        recommended_actions=analysis.get('recommended_actions'),
        risk_score=int(analysis.get('risk_score') or 0),
    )
    db.add(ra)
    await db.flush()
    await db.commit()

    return {'id': str(ra.id), **analysis}


async def list_analyses(db: AsyncSession, limit: int = 50, offset: int = 0):
    q = select(RegulatoryAnalysis).order_by(RegulatoryAnalysis.created_at.desc()).limit(limit).offset(offset)
    res = await db.execute(q)
    return res.scalars().all()


async def get_analysis(db: AsyncSession, analysis_id: str):
    q = select(RegulatoryAnalysis).where(RegulatoryAnalysis.id == analysis_id)
    res = await db.execute(q)
    return res.scalar_one_or_none()
