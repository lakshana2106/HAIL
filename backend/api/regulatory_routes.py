from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any

from backend.db.database import get_db
from backend.services.regulatory_service import analyze, list_analyses, get_analysis
from backend.schemas.regulatory_schema import RegulatoryAnalyzeRequest

router = APIRouter()


@router.post('/regulatory/analyze')
async def regulatory_analyze(payload: RegulatoryAnalyzeRequest, db: AsyncSession = Depends(get_db)) -> Any:
    if not payload.query and not payload.document_id:
        raise HTTPException(status_code=400, detail='query or document_id required')
    result = await analyze(db, query=payload.query, document_id=payload.document_id)
    return result


@router.get('/regulatory/analyses')
async def regulatory_list(db: AsyncSession = Depends(get_db)) -> Any:
    items = await list_analyses(db)
    out = []
    for i in items:
        out.append({'id': str(i.id), 'title': i.title, 'risk_score': i.risk_score, 'created_at': i.created_at.isoformat()})
    return {'data': out}


@router.get('/regulatory/analyses/{analysis_id}')
async def regulatory_get(analysis_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    item = await get_analysis(db, analysis_id)
    if not item:
        raise HTTPException(status_code=404, detail='not found')
    return {
        'id': str(item.id),
        'title': item.title,
        'summary': item.summary,
        'impact_analysis': item.impact_analysis,
        'affected_areas': item.affected_areas,
        'compliance_risks': item.compliance_risks,
        'recommended_actions': item.recommended_actions,
        'risk_score': item.risk_score,
        'created_at': item.created_at.isoformat(),
    }
