from __future__ import annotations

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.database import get_db
from backend.services.document_service import index_document, list_documents
from backend.services.rag_service import rag_query

router = APIRouter()


@router.post('/documents/upload')
async def upload_document(file: UploadFile = File(...)):
    content = await file.read()
    # store temporarily in server storage; for now respond with size and filename
    return {'filename': file.filename, 'size': len(content)}


@router.post('/documents/index')
async def index_doc(title: str, filename: str, file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    content = await file.read()
    try:
        doc_id, num_chunks = await index_document(db, title=title, filename=filename, file_bytes=content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {'document_id': doc_id, 'chunks': num_chunks}


@router.get('/documents')
async def documents(db: AsyncSession = Depends(get_db)):
    docs = await list_documents(db)
    out = []
    for d in docs:
        out.append({'id': str(d.id), 'title': d.title, 'filename': d.filename, 'uploaded_at': d.uploaded_at.isoformat()})
    return {'data': out}


@router.post('/rag/query')
async def rag_query_route(payload: dict, db: AsyncSession = Depends(get_db)):
    question = payload.get('question')
    if not question:
        raise HTTPException(status_code=400, detail='question required')
    return await rag_query(db, question, top_k=int(payload.get('top_k', 5)))
