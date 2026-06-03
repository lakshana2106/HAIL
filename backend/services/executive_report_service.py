from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.executive_report import ExecutiveReport
from backend.models.competitor import Competitor, CompetitorEvent
from backend.models.news import NewsEvent, NewsArticle
from backend.models.sentiment import SentimentInsight, ReviewSentiment
from backend.models.regulatory import RegulatoryUpdate
from backend.models.trend import MarketTrend
from backend.models.risk_alert import RiskAlert

logger = logging.getLogger(__name__)


async def _fetch_latest_news_signals(db: AsyncSession, limit: int = 20) -> List[Dict[str, Any]]:
    q = (
        select(NewsEvent.event_type, NewsEvent.title, NewsEvent.summary, NewsEvent.impact_level, NewsEvent.detected_at)
        .order_by(NewsEvent.detected_at.desc())
        .limit(limit)
    )
    rows = (await db.execute(q)).all()
    return [
        {
            'event_type': r.event_type,
            'title': r.title,
            'summary': r.summary,
            'impact_level': r.impact_level,
            'detected_at': r.detected_at.isoformat() if r.detected_at else None,
        }
        for r in rows
    ]


async def _fetch_latest_competitor_events(db: AsyncSession, limit: int = 20) -> List[Dict[str, Any]]:
    q = (
        select(CompetitorEvent.event_type, CompetitorEvent.title, CompetitorEvent.description, CompetitorEvent.detected_at)
        .order_by(CompetitorEvent.detected_at.desc())
        .limit(limit)
    )
    rows = (await db.execute(q)).all()
    return [
        {
            'event_type': r.event_type,
            'title': r.title,
            'description': r.description,
            'detected_at': r.detected_at.isoformat() if r.detected_at else None,
        }
        for r in rows
    ]


async def _fetch_latest_sentiment_insights(db: AsyncSession, limit: int = 10) -> List[Dict[str, Any]]:
    q = (
        select(SentimentInsight.company_name, SentimentInsight.overall_sentiment, SentimentInsight.positive_themes,
               SentimentInsight.negative_themes, SentimentInsight.emerging_issues, SentimentInsight.recommendations,
               SentimentInsight.generated_at)
        .order_by(SentimentInsight.generated_at.desc())
        .limit(limit)
    )
    rows = (await db.execute(q)).all()
    out: List[Dict[str, Any]] = []
    for r in rows:
        out.append({
            'company_name': r.company_name,
            'overall_sentiment': r.overall_sentiment,
            'positive_themes': r.positive_themes or [],
            'negative_themes': r.negative_themes or [],
            'emerging_issues': r.emerging_issues or [],
            'recommendations': r.recommendations or [],
            'generated_at': r.generated_at.isoformat() if r.generated_at else None,
        })
    return out


async def _fetch_latest_regulatory_analyses(db: AsyncSession, limit: int = 10) -> List[Dict[str, Any]]:
    # In this repo regulatory analysis persisted to regulatory_analyses via models/regulatory.py
    try:
        from backend.models.regulatory import RegulatoryAnalysis

        q = (
            select(RegulatoryAnalysis.title, RegulatoryAnalysis.summary, RegulatoryAnalysis.impact_analysis,
                   RegulatoryAnalysis.affected_areas, RegulatoryAnalysis.compliance_risks,
                   RegulatoryAnalysis.recommended_actions, RegulatoryAnalysis.risk_score, RegulatoryAnalysis.created_at)
            .order_by(RegulatoryAnalysis.created_at.desc())
            .limit(limit)
        )
        rows = (await db.execute(q)).all()
        return [
            {
                'title': r.title,
                'summary': r.summary,
                'impact_analysis': r.impact_analysis,
                'affected_areas': r.affected_areas or [],
                'compliance_risks': r.compliance_risks or [],
                'recommended_actions': r.recommended_actions or [],
                'risk_score': r.risk_score,
                'created_at': r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]
    except Exception as exc:
        logger.warning('Regulatory analyses fetch failed: %s', exc)
        return []


async def _fetch_latest_trend_analyses(db: AsyncSession, limit: int = 10) -> List[Dict[str, Any]]:
    q = (
        select(MarketTrend.trend_name, MarketTrend.trend_category, MarketTrend.trend_score, MarketTrend.growth_rate,
               MarketTrend.confidence_score, MarketTrend.summary, MarketTrend.market_impact,
               MarketTrend.opportunities, MarketTrend.recommendations, MarketTrend.risks)
        .order_by(MarketTrend.created_at.desc().nullslast())
        .limit(limit)
    )
    rows = (await db.execute(q)).all()
    out: List[Dict[str, Any]] = []
    for r in rows:
        out.append({
            'trend_name': r.trend_name,
            'trend_category': r.trend_category,
            'trend_score': r.trend_score,
            'growth_rate': r.growth_rate,
            'confidence_score': r.confidence_score,
            'summary': r.summary,
            'market_impact': r.market_impact,
            'opportunities': r.opportunities or [],
            'recommendations': r.recommendations or [],
            'risks': r.risks or [],
        })
    return out


async def _fetch_latest_risk_assessment(db: AsyncSession, limit: int = 10) -> List[Dict[str, Any]]:
    q = (
        select(RiskAlert.risk_type, RiskAlert.severity, RiskAlert.risk_score, RiskAlert.title,
               RiskAlert.impact_assessment, RiskAlert.recommendations, RiskAlert.confidence_score, RiskAlert.created_at)
        .order_by(RiskAlert.created_at.desc())
        .limit(limit)
    )
    rows = (await db.execute(q)).all()
    out: List[Dict[str, Any]] = []
    for r in rows:
        out.append({
            'risk_type': r.risk_type,
            'severity': r.severity,
            'risk_score': r.risk_score,
            'title': r.title,
            'impact_assessment': r.impact_assessment,
            'recommendations': r.recommendations or [],
            'confidence_score': r.confidence_score,
            'created_at': r.created_at.isoformat() if r.created_at else None,
        })
    return out


async def collect_report_signals(db: AsyncSession) -> Dict[str, Any]:
    """Collect live DB aggregates used for executive report synthesis."""
    # keep sequential to reduce DB load; can be parallelized later
    news = await _fetch_latest_news_signals(db)
    competitor = await _fetch_latest_competitor_events(db)
    sentiment = await _fetch_latest_sentiment_insights(db)
    regulatory = await _fetch_latest_regulatory_analyses(db)
    trends = await _fetch_latest_trend_analyses(db)
    risk = await _fetch_latest_risk_assessment(db)

    return {
        'news_signals': news,
        'competitor_events': competitor,
        'sentiment_insights': sentiment,
        'regulatory_analyses': regulatory,
        'trend_analyses': trends,
        'risk_alerts': risk,
    }


async def create_executive_report(db: AsyncSession, data: Dict[str, Any]) -> ExecutiveReport:
    report = ExecutiveReport(
        title=data['title'],
        report_type=data.get('report_type') or 'Executive',
        executive_summary=data.get('executive_summary'),
        market_overview=data.get('market_overview'),
        competitor_analysis=data.get('competitor_analysis'),
        sentiment_analysis=data.get('sentiment_analysis'),
        regulatory_analysis=data.get('regulatory_analysis'),
        trend_analysis=data.get('trend_analysis'),
        risk_analysis=data.get('risk_analysis'),
        opportunities=data.get('opportunities') or [],
        recommendations=data.get('recommendations') or [],
    )
    db.add(report)
    await db.flush()
    await db.commit()
    await db.refresh(report)
    return report


async def list_reports(db: AsyncSession, limit: int = 20, offset: int = 0) -> List[ExecutiveReport]:
    q = select(ExecutiveReport).order_by(ExecutiveReport.generated_at.desc().nullslast()).limit(limit).offset(offset)
    res = await db.execute(q)
    return list(res.scalars().all())


async def get_report(db: AsyncSession, report_id: str) -> Optional[ExecutiveReport]:
    res = await db.execute(select(ExecutiveReport).where(ExecutiveReport.id == report_id))
    return res.scalar_one_or_none()


async def get_latest_report(db: AsyncSession) -> Optional[ExecutiveReport]:
    res = await db.execute(
        select(ExecutiveReport).order_by(ExecutiveReport.generated_at.desc().nullslast()).limit(1)
    )
    return res.scalar_one_or_none()

