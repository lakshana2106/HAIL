from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.database import get_db
from backend.agents.executive_report_agent import ExecutiveReportAgent
from backend.services.executive_report_service import create_executive_report, get_latest_report, get_report, list_reports
from backend.schemas.executive_report_schema import (
    ExecutiveReportGenerateRequest,
    ExecutiveReportGenerateResult,
    ExecutiveReportOut,
    ExecutiveReportListItem,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=['reports'])


@router.post('/reports/generate', response_model=ExecutiveReportGenerateResult)
async def generate_report(payload: ExecutiveReportGenerateRequest, db: AsyncSession = Depends(get_db)) -> Any:
    title = payload.title or 'Executive Market Intelligence Report'
    agent = ExecutiveReportAgent(db)

    agent_result = await agent.run(
        title=title,
        report_type=payload.report_type.value,
        include_opportunities=payload.include_opportunities,
        include_recommendations=payload.include_recommendations,
    )

    report_payload = agent_result['report_payload']

    created = await create_executive_report(
        db,
        {
            'title': title,
            'report_type': payload.report_type.value,
            **report_payload,
        },
    )

    return ExecutiveReportGenerateResult(
        report=ExecutiveReportOut(
            id=str(created.id),
            title=created.title,
            report_type=created.report_type,
            executive_summary=created.executive_summary,
            market_overview=created.market_overview,
            competitor_analysis=created.competitor_analysis,
            sentiment_analysis=created.sentiment_analysis,
            regulatory_analysis=created.regulatory_analysis,
            trend_analysis=created.trend_analysis,
            risk_analysis=created.risk_analysis,
            opportunities=created.opportunities or [],
            recommendations=created.recommendations or [],
            generated_at=created.generated_at,
        ),
        signals_used=agent_result.get('signals_used', {}),
    )


@router.get('/reports', response_model=Dict[str, Any])
async def list_existing_reports(limit: int = 20, offset: int = 0, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    items = await list_reports(db, limit=limit, offset=offset)
    return {
        'data': [
            ExecutiveReportOut.model_validate(
                {
                    'id': str(i.id),
                    'title': i.title,
                    'report_type': i.report_type,
                    'executive_summary': i.executive_summary,
                    'market_overview': i.market_overview,
                    'competitor_analysis': i.competitor_analysis,
                    'sentiment_analysis': i.sentiment_analysis,
                    'regulatory_analysis': i.regulatory_analysis,
                    'trend_analysis': i.trend_analysis,
                    'risk_analysis': i.risk_analysis,
                    'opportunities': i.opportunities or [],
                    'recommendations': i.recommendations or [],
                    'generated_at': i.generated_at,
                }
            ).model_dump()
            for i in items
        ],
        'meta': {'total': len(items), 'limit': limit, 'offset': offset},
    }


@router.get('/reports/latest', response_model=Dict[str, Any])
async def latest_report(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    item = await get_latest_report(db)
    if not item:
        raise HTTPException(status_code=404, detail='No reports found')

    out = ExecutiveReportOut(
        id=str(item.id),
        title=item.title,
        report_type=item.report_type,
        executive_summary=item.executive_summary,
        market_overview=item.market_overview,
        competitor_analysis=item.competitor_analysis,
        sentiment_analysis=item.sentiment_analysis,
        regulatory_analysis=item.regulatory_analysis,
        trend_analysis=item.trend_analysis,
        risk_analysis=item.risk_analysis,
        opportunities=item.opportunities or [],
        recommendations=item.recommendations or [],
        generated_at=item.generated_at,
    )

    return {'data': out.model_dump()}


@router.get('/reports/{id}', response_model=Dict[str, Any])
async def report_detail(id: str, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    item = await get_report(db, id)
    if not item:
        raise HTTPException(status_code=404, detail='Report not found')

    out = ExecutiveReportOut(
        id=str(item.id),
        title=item.title,
        report_type=item.report_type,
        executive_summary=item.executive_summary,
        market_overview=item.market_overview,
        competitor_analysis=item.competitor_analysis,
        sentiment_analysis=item.sentiment_analysis,
        regulatory_analysis=item.regulatory_analysis,
        trend_analysis=item.trend_analysis,
        risk_analysis=item.risk_analysis,
        opportunities=item.opportunities or [],
        recommendations=item.recommendations or [],
        generated_at=item.generated_at,
    )

    # Dashboard-ready projections
    # - Executive Summary Cards (derived from summary fields)
    cards = [
        {
            'executive_summary': out.executive_summary or '',
            'market_overview': out.market_overview or '',
            'risk_analysis': out.risk_analysis or '',
        }
    ]

    timeline = [
        ExecutiveReportListItem(
            id=out.id,
            title=out.title,
            report_type=out.report_type,
            generated_at=out.generated_at,
        )
    ]

    return {
        'data': out.model_dump(),
        'dashboard': {
            'executive_summary_cards': cards,
            'opportunity_cards': out.opportunities,
            'recommendation_panels': out.recommendations,
            'report_timeline': [t.model_dump() for t in timeline],
        },
    }

