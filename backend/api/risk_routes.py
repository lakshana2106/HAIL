from __future__ import annotations

import logging
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.database import get_db
from backend.agents.risk_agent import RiskAgent
from backend.models.risk_alert import RiskAlert
from backend.schemas.risk_schema import (
    CriticalAlertsResponse,
    RiskAnalyzeRequest,
    RiskAlertOut,
    RiskHeatmapResponse,
    RiskLeaderboardResponse,
    RiskTimelineResponse,
    SeverityDistributionResponse,
)
from backend.services.risk_service import (
    critical_alerts,
    dashboard_heatmap,
    dashboard_leaderboard,
    list_recent_signals,
    list_risk_alerts,
    risk_timeline,
    severity_distribution,
    get_risk_alert,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=['risks'])


@router.post('/risks/analyze')
async def analyze_risks(payload: RiskAnalyzeRequest, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    agent = RiskAgent(db)
    return await agent.run(top_k_signals=payload.top_k_signals)


@router.get('/risks', response_model=Dict[str, Any])
async def get_risks(limit: int = 20, offset: int = 0, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    items = await list_risk_alerts(db, limit=limit, offset=offset, high_only=False)
    return {
        'data': [RiskAlertOut.model_validate(i).model_dump() for i in items],
        'meta': {'total': len(items), 'limit': limit, 'offset': offset},
    }


@router.get('/risks/high', response_model=Dict[str, Any])
async def get_high_risks(limit: int = 20, offset: int = 0, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    items = await list_risk_alerts(db, limit=limit, offset=offset, high_only=True)
    return {
        'data': [RiskAlertOut.model_validate(i).model_dump() for i in items],
        'meta': {'total': len(items), 'limit': limit, 'offset': offset},
    }


@router.get('/risks/{id}', response_model=Dict[str, Any])
async def get_risk_detail(id: str, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    alert = await get_risk_alert(db, id)
    if not alert:
        raise HTTPException(status_code=404, detail='Risk alert not found')

    # Use recent signals as context for UI; avoids join complexity.
    recent_signals = await list_recent_signals(db, limit=10)

    return {
        'alert': RiskAlertOut.model_validate(alert).model_dump(),
        'recent_signals': [
            {
                'id': str(s.id),
                'source_type': s.source_type,
                'source_id': s.source_id,
                'signal_text': s.signal_text,
                'signal_weight': s.signal_weight,
                'created_at': s.created_at,
            }
            for s in recent_signals
        ],
    }


@router.get('/risks/dashboard', response_model=Dict[str, Any])
async def get_dashboard(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    heatmap = await dashboard_heatmap(db)
    leaderboard = await dashboard_leaderboard(db)
    dist = await severity_distribution(db)
    timeline = await risk_timeline(db)
    critical = await critical_alerts(db, limit=10)

    return {
        'heatmap': RiskHeatmapResponse(items=[{
            'risk_category': i['risk_category'],
            'severity': i['severity'],
            'count': i['count'],
            'avg_risk_score': i['avg_risk_score'],
        } for i in heatmap]).model_dump(),
        'leaderboard': RiskLeaderboardResponse(items=[{
            'rank': i['rank'],
            'risk_type': i['risk_type'],
            'severity': i['severity'],
            'risk_score': i['risk_score'],
            'confidence_score': i.get('confidence_score', 0.0),
            'title': i['title'],
        } for i in leaderboard]).model_dump(),
        'severity_distribution': SeverityDistributionResponse(distribution=dist).model_dump(),
        'timeline': RiskTimelineResponse(points=[{
            'period': p['period'],
            'count': p['count'],
            'avg_risk_score': p['avg_risk_score'],
        } for p in timeline]).model_dump(),
        'critical_alerts': CriticalAlertsResponse(items=[RiskAlertOut.model_validate(a).model_dump() for a in critical]).model_dump(),
    }

