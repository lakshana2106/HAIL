from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from backend.db.database import get_db
from backend.models.recommendation import AgentRecommendation

router = APIRouter()
logger = logging.getLogger(__name__)


class RecommendationOut(BaseModel):
    id: str
    agent_source: str
    recommendation_text: str
    status: str
    created_at: Any


@router.get('/recommendations/pending', response_model=List[RecommendationOut])
async def list_pending_recommendations(db: AsyncSession = Depends(get_db)):
    """Lists agent recommendations awaiting human approval."""
    q = select(AgentRecommendation).where(AgentRecommendation.status == 'pending').order_by(AgentRecommendation.created_at.desc())
    res = await db.execute(q)
    items = res.scalars().all()
    return items


@router.post('/recommendations/{rec_id}/approve')
async def approve_recommendation(rec_id: str, db: AsyncSession = Depends(get_db)):
    """Approves an agent recommendation."""
    q = select(AgentRecommendation).where(AgentRecommendation.id == rec_id)
    res = await db.execute(q)
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    
    item.status = 'approved'
    await db.commit()
    return {"status": "success", "message": "Recommendation approved"}


@router.post('/recommendations/{rec_id}/reject')
async def reject_recommendation(rec_id: str, db: AsyncSession = Depends(get_db)):
    """Rejects an agent recommendation."""
    q = select(AgentRecommendation).where(AgentRecommendation.id == rec_id)
    res = await db.execute(q)
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    
    item.status = 'rejected'
    await db.commit()
    return {"status": "success", "message": "Recommendation rejected"}
