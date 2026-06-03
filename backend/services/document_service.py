from __future__ import annotations

import os
import uuid
from typing import List, Tuple
from io import BytesIO

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.document import Document, DocumentChunk, Base
from backend.services.embedding_service import embed_texts
from backend.services.qdrant_service import ensure_collection, upsert_vectors

from PyPDF2 import PdfReader

CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', '1000'))
CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', '200'))
VECTOR_COLLECTION = os.getenv('VECTOR_COLLECTION', 'documents')


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(pdf_bytes))
    text_parts = []
    for page in reader.pages:
        try:
            text_parts.append(page.extract_text() or '')
        except Exception:
            continue
    return '\n'.join(text_parts)


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk_words = words[i:i + chunk_size]
        chunks.append(' '.join(chunk_words))
        i += chunk_size - overlap
    return chunks


async def index_document(db: AsyncSession, title: str, filename: str, file_bytes: bytes) -> Tuple[str, int]:
    """Save document metadata, chunk, embed and push vectors to Qdrant. Returns (document_id, num_chunks)"""
    text = extract_text_from_pdf_bytes(file_bytes)
    chunks = chunk_text(text)

    # persist document
    doc = Document(title=title, filename=filename, metadata={})
    db.add(doc)
    await db.flush()

    # ensure qdrant collection exists
    embeddings = embed_texts(chunks)
    vector_size = len(embeddings[0]) if embeddings else 0
    ensure_collection(VECTOR_COLLECTION, vector_size=vector_size)

    points = []
    for idx, (chunk_text, emb) in enumerate(zip(chunks, embeddings)):
        qid = str(uuid.uuid4())
        chunk = DocumentChunk(document_id=doc.id, chunk_index=idx, text=chunk_text, qdrant_id=qid)
        db.add(chunk)
        points.append({'id': qid, 'vector': emb, 'payload': {'document_id': str(doc.id), 'chunk_index': idx}})

    await db.commit()

    # upsert to Qdrant
    upsert_vectors(VECTOR_COLLECTION, points)

    return str(doc.id), len(chunks)


async def list_documents(db: AsyncSession):
    q = select(Document)
    res = await db.execute(q)
    return res.scalars().all()
