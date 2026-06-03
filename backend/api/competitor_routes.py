from __future__ import annotations

import logging
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.agents.competitor_agent import CompetitorAgent
from backend.db.database import get_db
from backend.models.competitor import Competitor, CompetitorProduct
from backend.schemas.competitor_schema import (
    CompetitorAnalysisRequest,
    CompetitorAnalysisOut,
    CompetitorEventOut,
    CompetitorOut,
    CompetitorProductOut,
    CompetitorSyncRequest,
    CompetitorSyncResult,
)
from backend.services.competitor_service import list_competitors_db, list_events

logger = logging.getLogger(__name__)

router = APIRouter(tags=['competitors'])

# Target competitors for bulk sync
_DEFAULT_COMPETITORS = [
    {'company_name': 'HDFC Bank', 'website': 'https://www.hdfcbank.com', 'sector': 'Banking'},
    {'company_name': 'ICICI Bank', 'website': 'https://www.icicibank.com', 'sector': 'Banking'},
    {'company_name': 'Axis Bank', 'website': 'https://www.axisbank.com', 'sector': 'Banking'},
    {'company_name': 'SBI', 'website': 'https://sbi.co.in', 'sector': 'Banking'},
    {'company_name': 'Kotak Mahindra Bank', 'website': 'https://www.kotak.com', 'sector': 'Banking'},
    {'company_name': 'Paytm', 'website': 'https://paytm.com', 'sector': 'FinTech'},
    {'company_name': 'PhonePe', 'website': 'https://www.phonepe.com', 'sector': 'FinTech'},
    {'company_name': 'Razorpay', 'website': 'https://razorpay.com', 'sector': 'FinTech'},
    {'company_name': 'CRED', 'website': 'https://cred.club', 'sector': 'FinTech'},
]


@router.post('/competitors/sync', response_model=CompetitorSyncResult)
async def sync_competitor(payload: CompetitorSyncRequest, db: AsyncSession = Depends(get_db)):
    """Scrape a single competitor and detect changes."""
    agent = CompetitorAgent(db)
    result = await agent.run(
        payload.company_name, payload.website,
        sector=payload.sector, description=payload.description,
    )
    return result


@router.post('/competitors/sync-all')
async def sync_all_competitors(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    """Trigger scrape + change detection for all default competitors."""
    agent = CompetitorAgent(db)
    results = []
    for c in _DEFAULT_COMPETITORS:
        try:
            r = await agent.run(c['company_name'], c['website'], sector=c['sector'])
            results.append({'company': c['company_name'], 'status': 'ok', **r})
        except Exception as exc:
            logger.error('sync_all failed for %s: %s', c['company_name'], exc)
            results.append({'company': c['company_name'], 'status': 'error', 'detail': str(exc)})
    return {'results': results}


# NOTE: /competitors/events MUST be declared before /competitors/{competitor_id}
# to avoid FastAPI routing /competitors/events as a path parameter match.
@router.get('/competitors/events', response_model=List[CompetitorEventOut])
async def get_competitor_events(
    competitor_id: str = Query(default=None),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0),
    db: AsyncSession = Depends(get_db),
):
    """Recent competitor activity feed — supports optional filter by competitor_id."""
    events = await list_events(db, competitor_id=competitor_id, limit=limit, offset=offset)
    return [
        CompetitorEventOut(
            id=str(e.id),
            competitor_id=str(e.competitor_id),
            event_type=e.event_type,
            title=e.title,
            description=e.description,
            detected_at=e.detected_at,
        )
        for e in events
    ]


@router.get('/competitors', response_model=List[CompetitorOut])
async def get_competitors(db: AsyncSession = Depends(get_db)):
    """List all tracked competitors with their products."""
    comps = await list_competitors_db(db)
    out = []
    for c in comps:
        products_rows = (
            await db.execute(select(CompetitorProduct).where(CompetitorProduct.competitor_id == c.id))
        ).scalars().all()
        out.append(
            CompetitorOut(
                id=str(c.id),
                company_name=c.company_name,
                website=c.website,
                sector=c.sector,
                description=c.description,
                created_at=c.created_at,
                products=[
                    CompetitorProductOut(
                        id=str(p.id),
                        product_name=p.product_name,
                        category=p.category,
                        interest_rate=p.interest_rate,
                        pricing_info=p.pricing_info,
                        features=p.features,
                        last_updated=p.last_updated,
                    )
                    for p in products_rows
                ],
            )
        )
    return out


@router.get('/competitors/{competitor_id}', response_model=CompetitorOut)
async def get_competitor(competitor_id: str, db: AsyncSession = Depends(get_db)):
    """Get a single competitor with full product detail."""
    comp = (
        await db.execute(select(Competitor).where(Competitor.id == competitor_id))
    ).scalar_one_or_none()
    if not comp:
        raise HTTPException(status_code=404, detail='Competitor not found')

    products_rows = (
        await db.execute(select(CompetitorProduct).where(CompetitorProduct.competitor_id == comp.id))
    ).scalars().all()

    return CompetitorOut(
        id=str(comp.id),
        company_name=comp.company_name,
        website=comp.website,
        sector=comp.sector,
        description=comp.description,
        created_at=comp.created_at,
        products=[
            CompetitorProductOut(
                id=str(p.id),
                product_name=p.product_name,
                category=p.category,
                interest_rate=p.interest_rate,
                pricing_info=p.pricing_info,
                features=p.features,
                last_updated=p.last_updated,
            )
            for p in products_rows
        ],
    )


@router.post('/competitors/analyze', response_model=CompetitorAnalysisOut)
async def analyze_competitor(payload: CompetitorAnalysisRequest, db: AsyncSession = Depends(get_db)):
    """Run Gemini-powered competitive analysis for a specific competitor."""
    agent = CompetitorAgent(db)
    result = await agent.analyze(payload.competitor_id)
    if 'error' in result:
        raise HTTPException(status_code=404, detail=result['error'])
    return result
