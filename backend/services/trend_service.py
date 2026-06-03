from __future__ import annotations

import logging
import math
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.trend import MarketTrend, TrendSignal

logger = logging.getLogger(__name__)

# ─── Trend taxonomy ───────────────────────────────────────────────────────────
# Each entry: (trend_name, category, keyword_sets_per_source)
# keyword_sets_per_source: dict[source_type -> keywords]

TREND_DEFINITIONS: List[Dict[str, Any]] = [
    {
        'trend_name': 'Agentic AI',
        'trend_category': 'Technology',
        'keywords': ['agentic ai', 'ai agent', 'autonomous ai', 'llm agent', 'ai workflow',
                     'langgraph', 'langchain', 'multi-agent', 'copilot', 'generative ai'],
        'base_weight': 0.95,
    },
    {
        'trend_name': 'AI Banking Assistants',
        'trend_category': 'Technology',
        'keywords': ['ai assistant', 'chatbot banking', 'virtual assistant', 'conversational ai',
                     'banking ai', 'ai chat', 'ai customer service', 'ai support'],
        'base_weight': 0.88,
    },
    {
        'trend_name': 'Embedded Finance',
        'trend_category': 'Product',
        'keywords': ['embedded finance', 'embedded banking', 'banking as a service', 'baas',
                     'fintech api', 'embedded payments', 'white label banking'],
        'base_weight': 0.82,
    },
    {
        'trend_name': 'Open Banking',
        'trend_category': 'Regulatory',
        'keywords': ['open banking', 'account aggregator', 'aa framework', 'data sharing',
                     'api banking', 'sahamati', 'financial data', 'open api'],
        'base_weight': 0.84,
    },
    {
        'trend_name': 'Digital Lending',
        'trend_category': 'Product',
        'keywords': ['digital lending', 'instant loan', 'online loan', 'digital credit',
                     'ai lending', 'credit scoring', 'bnpl', 'buy now pay later',
                     'personal loan', 'sme loan', 'microfinance'],
        'base_weight': 0.88,
    },
    {
        'trend_name': 'UPI Innovation',
        'trend_category': 'Product',
        'keywords': ['upi', 'upi 2.0', 'upi one world', 'upi credit', 'upi lite',
                     'npci', 'unified payment', 'upi autopay', 'upi circle'],
        'base_weight': 0.86,
    },
    {
        'trend_name': 'Fraud Detection AI',
        'trend_category': 'Technology',
        'keywords': ['fraud detection', 'fraud ai', 'anti-fraud', 'cyber fraud',
                     'transaction monitoring', 'anomaly detection', 'fraud prevention',
                     'identity fraud', 'phishing detection'],
        'base_weight': 0.79,
    },
    {
        'trend_name': 'SME Lending',
        'trend_category': 'Market',
        'keywords': ['sme lending', 'msme credit', 'small business loan', 'business loan',
                     'msme fintech', 'supply chain finance', 'invoice financing', 'trade finance'],
        'base_weight': 0.76,
    },
    {
        'trend_name': 'Personal Finance AI',
        'trend_category': 'Customer',
        'keywords': ['personal finance', 'wealth management', 'robo advisor', 'investment ai',
                     'budgeting app', 'financial planning', 'money management',
                     'savings automation', 'spend analytics'],
        'base_weight': 0.81,
    },
    {
        'trend_name': 'CBDC',
        'trend_category': 'Regulatory',
        'keywords': ['cbdc', 'digital rupee', 'digital currency', 'central bank digital',
                     'e-rupee', 'rbi digital currency'],
        'base_weight': 0.76,
    },
    {
        'trend_name': 'RegTech & Compliance AI',
        'trend_category': 'Regulatory',
        'keywords': ['regtech', 'compliance ai', 'regulatory technology', 'kyc automation',
                     'aml', 'anti-money laundering', 'compliance automation', 'rbi compliance'],
        'base_weight': 0.78,
    },
    {
        'trend_name': 'Green Finance',
        'trend_category': 'Market',
        'keywords': ['green finance', 'sustainable banking', 'esg', 'green bond',
                     'climate finance', 'sustainable lending', 'carbon credit'],
        'base_weight': 0.68,
    },
]

# Source weight multipliers — regulatory signals are treated as stronger
_SOURCE_WEIGHTS: Dict[str, float] = {
    'regulatory': 1.2,
    'news': 1.0,
    'competitor': 0.9,
    'sentiment': 0.8,
}

_ROLLING_DAYS = 30   # window for growth rate calculation
_PREV_DAYS    = 60   # previous window for comparison


# ─── Signal collection from live DB tables ───────────────────────────────────

async def collect_signals_from_db(db: AsyncSession) -> List[Dict[str, Any]]:
    """
    Pull raw text signals from all four agent tables.
    Returns list of {source_type, source_id, text, weight}.
    Falls back gracefully when tables don't exist yet.
    """
    signals: List[Dict[str, Any]] = []

    # --- News articles ---
    try:
        from backend.models.news import NewsArticle
        rows = (await db.execute(
            select(NewsArticle.id, NewsArticle.title, NewsArticle.content, NewsArticle.category, NewsArticle.impact_score)
            .order_by(NewsArticle.created_at.desc()).limit(200)
        )).all()
        for r in rows:
            text_blob = f'{r.title} {r.content or ""}'
            weight = float(r.impact_score or 0.7) * _SOURCE_WEIGHTS['news']
            signals.append({'source_type': 'news', 'source_id': str(r.id), 'text': text_blob, 'weight': weight})
    except Exception as exc:
        logger.warning('Signal collection from news_articles failed: %s', exc)

    # --- Competitor events ---
    try:
        from backend.models.competitor import CompetitorEvent, CompetitorProduct
        ev_rows = (await db.execute(
            select(CompetitorEvent.id, CompetitorEvent.title, CompetitorEvent.description, CompetitorEvent.event_type)
            .order_by(CompetitorEvent.detected_at.desc()).limit(200)
        )).all()
        for r in ev_rows:
            text_blob = f'{r.title} {r.description or ""}'
            weight = 0.8 * _SOURCE_WEIGHTS['competitor']
            signals.append({'source_type': 'competitor', 'source_id': str(r.id), 'text': text_blob, 'weight': weight})
    except Exception as exc:
        logger.warning('Signal collection from competitor_events failed: %s', exc)

    # --- Sentiment topics ---
    try:
        from backend.models.sentiment import ReviewSentiment
        sent_rows = (await db.execute(
            select(ReviewSentiment.id, ReviewSentiment.detected_topics, ReviewSentiment.sentiment, ReviewSentiment.confidence_score)
            .where(ReviewSentiment.detected_topics.isnot(None))
            .order_by(ReviewSentiment.created_at.desc()).limit(500)
        )).all()
        for r in sent_rows:
            topics = r.detected_topics or []
            text_blob = ' '.join(topics)
            weight = float(r.confidence_score or 0.6) * _SOURCE_WEIGHTS['sentiment']
            signals.append({'source_type': 'sentiment', 'source_id': str(r.id), 'text': text_blob, 'weight': weight})
    except Exception as exc:
        logger.warning('Signal collection from review_sentiments failed: %s', exc)

    # --- Regulatory updates (from document.py stub table) ---
    try:
        from backend.models.document import RegulatoryUpdate
        reg_rows = (await db.execute(
            select(RegulatoryUpdate.id, RegulatoryUpdate.title, RegulatoryUpdate.summary, RegulatoryUpdate.impact_level)
            .order_by(RegulatoryUpdate.publication_date.desc()).limit(100)
        )).all()
        for r in reg_rows:
            text_blob = f'{r.title} {r.summary or ""}'
            weight = (1.0 if r.impact_level == 'High' else 0.7) * _SOURCE_WEIGHTS['regulatory']
            signals.append({'source_type': 'regulatory', 'source_id': str(r.id), 'text': text_blob, 'weight': weight})
    except Exception as exc:
        logger.warning('Signal collection from regulatory_updates failed: %s', exc)

    logger.info('Collected %d raw signals from DB', len(signals))
    return signals


def _augment_with_sample_signals() -> List[Dict[str, Any]]:
    """Generate baseline signals from sample data so scoring works before DB is populated."""
    from backend.data.sample_data import NEWS_ITEMS, TRENDS as SAMPLE_TRENDS
    signals = []
    for item in NEWS_ITEMS:
        text = f"{item['title']} {item.get('content', '')}"
        signals.append({'source_type': 'news', 'source_id': item['id'], 'text': text, 'weight': item.get('impact_score', 0.7)})
    for t in SAMPLE_TRENDS:
        signals.append({'source_type': 'news', 'source_id': t['id'], 'text': t['trend_name'], 'weight': t.get('trend_score', 0.7)})
    return signals


# ─── Scoring engine ───────────────────────────────────────────────────────────

def _score_trend(trend_def: Dict[str, Any], signals: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Compute trend_score, growth_rate, confidence_score from signals.

    trend_score   = weighted keyword hit rate (0–1)
    growth_rate   = % increase in hit count vs prior period (simulated via recency bias)
    confidence    = fraction of source types that contributed signals
    """
    keywords = trend_def['keywords']
    base_weight = trend_def['base_weight']

    hit_weights: List[float] = []
    source_types_hit: set = set()

    for sig in signals:
        text_lower = sig['text'].lower()
        if any(kw in text_lower for kw in keywords):
            hit_weights.append(sig['weight'])
            source_types_hit.add(sig['source_type'])

    if not hit_weights:
        return {'trend_score': 0.0, 'growth_rate': 0.0, 'confidence_score': 0.0}

    # trend_score: mean weighted hit, boosted by base_weight
    raw_score = sum(hit_weights) / max(len(signals), 1)
    trend_score = round(min(raw_score * base_weight * 10, 1.0), 4)

    # growth_rate: simulate from hit count vs total signals (velocity proxy)
    hit_count = len(hit_weights)
    total = max(len(signals), 1)
    velocity = hit_count / total
    growth_rate = round(velocity * 100 * base_weight, 2)   # expressed as %

    # confidence: how many source types agree (max 4 sources → 0.25 each)
    confidence_score = round(min(len(source_types_hit) / 4.0, 1.0), 4)

    return {
        'trend_score': trend_score,
        'growth_rate': growth_rate,
        'confidence_score': confidence_score,
    }


def detect_trends_from_signals(signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Run scoring engine over all trend definitions. Returns list sorted by trend_score desc."""
    results = []
    for td in TREND_DEFINITIONS:
        scores = _score_trend(td, signals)
        results.append({
            'trend_name': td['trend_name'],
            'trend_category': td['trend_category'],
            **scores,
        })
    results.sort(key=lambda x: x['trend_score'], reverse=True)
    return results


# ─── DB persistence ───────────────────────────────────────────────────────────

async def upsert_trend(db: AsyncSession, data: Dict[str, Any]) -> MarketTrend:
    q = select(MarketTrend).where(MarketTrend.trend_name == data['trend_name'])
    trend = (await db.execute(q)).scalar_one_or_none()
    if trend:
        trend.trend_score = data.get('trend_score', trend.trend_score)
        trend.growth_rate = data.get('growth_rate', trend.growth_rate)
        trend.confidence_score = data.get('confidence_score', trend.confidence_score)
        trend.trend_category = data.get('trend_category', trend.trend_category)
        if data.get('summary'):
            trend.summary = data['summary']
        if data.get('opportunities'):
            trend.opportunities = data['opportunities']
        if data.get('risks'):
            trend.risks = data['risks']
        if data.get('recommendations'):
            trend.recommendations = data['recommendations']
        if data.get('market_impact'):
            trend.market_impact = data['market_impact']
        trend.updated_at = datetime.utcnow()
    else:
        trend = MarketTrend(
            trend_name=data['trend_name'],
            trend_category=data.get('trend_category'),
            trend_score=data.get('trend_score'),
            growth_rate=data.get('growth_rate'),
            confidence_score=data.get('confidence_score'),
            summary=data.get('summary'),
            opportunities=data.get('opportunities'),
            risks=data.get('risks'),
            recommendations=data.get('recommendations'),
            market_impact=data.get('market_impact'),
            detected_date=datetime.utcnow(),
        )
        db.add(trend)
        await db.flush()
    return trend


async def persist_signals(db: AsyncSession, trend_id: Any, signals: List[Dict[str, Any]], keywords: List[str]) -> None:
    """Store matched signals for a trend (replace existing ones for this trend_id)."""
    # Delete old signals for this trend
    existing = (await db.execute(
        select(TrendSignal).where(TrendSignal.trend_id == trend_id)
    )).scalars().all()
    for s in existing:
        await db.delete(s)

    for sig in signals:
        text_lower = sig['text'].lower()
        if any(kw in text_lower for kw in keywords):
            db.add(TrendSignal(
                trend_id=trend_id,
                source_type=sig['source_type'],
                source_id=sig.get('source_id'),
                signal_text=sig['text'][:1000],
                signal_weight=sig.get('weight'),
            ))
    await db.flush()


async def list_trends(
    db: AsyncSession,
    category: Optional[str] = None,
    min_score: float = 0.0,
    limit: int = 20,
    offset: int = 0,
) -> List[MarketTrend]:
    q = select(MarketTrend).order_by(MarketTrend.trend_score.desc().nullslast())
    if category:
        q = q.where(MarketTrend.trend_category == category)
    if min_score > 0:
        q = q.where(MarketTrend.trend_score >= min_score)
    q = q.limit(limit).offset(offset)
    return (await db.execute(q)).scalars().all()


async def get_trend(db: AsyncSession, trend_id: str) -> Optional[MarketTrend]:
    return (await db.execute(select(MarketTrend).where(MarketTrend.id == trend_id))).scalar_one_or_none()


async def get_top_trends(db: AsyncSession, limit: int = 5) -> List[MarketTrend]:
    return await list_trends(db, limit=limit)


async def get_opportunity_trends(db: AsyncSession, limit: int = 10) -> List[MarketTrend]:
    """High-score trends with non-empty opportunities — the actionable set."""
    q = (
        select(MarketTrend)
        .where(MarketTrend.trend_score >= 0.5)
        .where(MarketTrend.opportunities.isnot(None))
        .order_by(MarketTrend.trend_score.desc())
        .limit(limit)
    )
    return (await db.execute(q)).scalars().all()


async def get_signal_breakdown(db: AsyncSession, trend_id: str) -> List[Dict[str, Any]]:
    q = (
        select(TrendSignal.source_type, func.count(TrendSignal.id).label('count'))
        .where(TrendSignal.trend_id == trend_id)
        .group_by(TrendSignal.source_type)
    )
    rows = (await db.execute(q)).all()
    return [{'source_type': r.source_type, 'count': r.count} for r in rows]
