from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.agents.trend_agent import TrendAgent, trend_forecast
from backend.db.database import get_db
from backend.models.trend import TrendSignal
from backend.schemas.trend_schema import (
    MarketTrendOut,
    SignalBreakdown,
    TrendAnalyzeRequest,
    TrendAnalysisOut,
    TrendForecastOut,
    TrendLeaderboardItem,
    TrendRunResult,
    TrendSignalOut,
)
from backend.services.trend_service import (
    get_opportunity_trends,
    get_signal_breakdown,
    get_top_trends,
    get_trend,
    list_trends,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=['trends'])


@router.post('/trends/analyze', response_model=Dict[str, Any])
async def run_full_analysis(db: AsyncSession = Depends(get_db)):
    """Collect all signals, score every trend, persist results."""
    agent = TrendAgent(db)
    return await agent.run()


@router.post('/trends/analyze/{trend_id}', response_model=TrendAnalysisOut)
async def analyze_single_trend(trend_id: str, db: AsyncSession = Depends(get_db)):
    """Run Gemini analysis on a single trend and persist the result."""
    agent = TrendAgent(db)
    result = await agent.generate_analysis(trend_id)
    if 'error' in result:
        raise HTTPException(status_code=404, detail=result['error'])
    return result


# ── Fixed paths MUST come before /{id} ──────────────────────────────────────

@router.get('/trends/top', response_model=List[MarketTrendOut])
async def get_top(
    limit: int = Query(default=5, le=20),
    db: AsyncSession = Depends(get_db),
):
    trends = await get_top_trends(db, limit=limit)
    return [_to_out(t) for t in trends]


@router.get('/trends/opportunities', response_model=List[MarketTrendOut])
async def get_opportunities(
    limit: int = Query(default=10, le=30),
    db: AsyncSession = Depends(get_db),
):
    trends = await get_opportunity_trends(db, limit=limit)
    return [_to_out(t) for t in trends]


@router.get('/trends/leaderboard', response_model=List[TrendLeaderboardItem])
async def get_leaderboard(
    limit: int = Query(default=12, le=30),
    db: AsyncSession = Depends(get_db),
):
    trends = await list_trends(db, limit=limit)
    result = []
    for i, t in enumerate(trends):
        breakdown = await get_signal_breakdown(db, str(t.id))
        result.append(TrendLeaderboardItem(
            rank=i + 1,
            trend_name=t.trend_name,
            trend_category=t.trend_category,
            trend_score=t.trend_score or 0.0,
            growth_rate=t.growth_rate or 0.0,
            confidence_score=t.confidence_score or 0.0,
            signal_sources=[b['source_type'] for b in breakdown],
        ))
    return result


@router.get('/trends/signals', response_model=Dict[str, Any])
async def get_signals_output(db: AsyncSession = Depends(get_db)):
    """Downstream-ready signals for Risk Agent, Executive Report Agent, LangGraph."""
    agent = TrendAgent(db)
    return await agent.get_signals_output()


@router.get('/trends/forecast', response_model=TrendForecastOut)
async def get_forecast(
    trend: str = Query(default='Agentic AI'),
):
    return trend_forecast(trend)


@router.get('/trends', response_model=List[MarketTrendOut])
async def get_trends(
    category: Optional[str] = Query(default=None),
    min_score: float = Query(default=0.0),
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0),
    db: AsyncSession = Depends(get_db),
):
    trends = await list_trends(db, category=category, min_score=min_score, limit=limit, offset=offset)
    return [_to_out(t) for t in trends]


@router.get('/trends/{trend_id}', response_model=MarketTrendOut)
async def get_trend_by_id(trend_id: str, db: AsyncSession = Depends(get_db)):
    trend = await get_trend(db, trend_id)
    if not trend:
        raise HTTPException(status_code=404, detail='Trend not found')
    return _to_out(trend)


@router.get('/trends/{trend_id}/signals', response_model=List[TrendSignalOut])
async def get_trend_signals(
    trend_id: str,
    limit: int = Query(default=20, le=100),
    db: AsyncSession = Depends(get_db),
):
    trend = await get_trend(db, trend_id)
    if not trend:
        raise HTTPException(status_code=404, detail='Trend not found')
    rows = (await db.execute(
        select(TrendSignal).where(TrendSignal.trend_id == trend.id).limit(limit)
    )).scalars().all()
    return [
        TrendSignalOut(
            id=str(s.id), source_type=s.source_type, source_id=s.source_id,
            signal_text=s.signal_text, signal_weight=s.signal_weight, created_at=s.created_at,
        )
        for s in rows
    ]


# ─── Helper ───────────────────────────────────────────────────────────────────

def _to_out(t: Any) -> MarketTrendOut:
    return MarketTrendOut(
        id=str(t.id),
        trend_name=t.trend_name,
        trend_category=t.trend_category,
        trend_score=t.trend_score,
        growth_rate=t.growth_rate,
        confidence_score=t.confidence_score,
        summary=t.summary,
        market_impact=t.market_impact,
        opportunities=t.opportunities,
        risks=t.risks,
        recommendations=t.recommendations,
        detected_date=t.detected_date,
        created_at=t.created_at,
        updated_at=t.updated_at,
    )
