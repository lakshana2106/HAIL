from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.data.sample_data import NEWS_ITEMS
from backend.models.news import NewsArticle, NewsEntity, NewsEvent
from backend.services.news_scraper import collect_all_sources, NEWS_SOURCES
from backend.services.news_service import (
    bulk_insert_articles,
    classify_article,
    detect_events,
    extract_entities,
    get_article,
    get_source_stats,
    get_trending_topics,
    list_articles,
    list_events,
)
from backend.services.news_analysis_service import analyze_article

logger = logging.getLogger(__name__)


class NewsAgent:
    """LangGraph-ready News Intelligence Agent."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run(self) -> Dict[str, Any]:
        """Full pipeline: collect → store → return summary."""
        raw_articles = await self.collect_news()
        inserted, skipped = await bulk_insert_articles(self.db, raw_articles)
        return {
            'inserted': inserted,
            'skipped': skipped,
            'sources_collected': len(NEWS_SOURCES),
        }

    async def collect_news(self) -> List[Dict[str, Any]]:
        return collect_all_sources()

    async def extract_entities(self, article_id: str) -> List[Dict[str, str]]:
        article = await get_article(self.db, article_id)
        if not article:
            return []
        return extract_entities(article.title, article.content or '')

    async def detect_events(self, article_id: str) -> List[Dict[str, str]]:
        article = await get_article(self.db, article_id)
        if not article:
            return []
        return detect_events(article.title, article.content or '')

    async def analyze(self, article_id: str) -> Dict[str, Any]:
        article = await get_article(self.db, article_id)
        if not article:
            return {'error': 'article not found'}

        entities_rows = (
            await self.db.execute(select(NewsEntity).where(NewsEntity.article_id == article.id))
        ).scalars().all()
        entity_names = [e.entity_name for e in entities_rows]

        return analyze_article(
            title=article.title,
            content=article.content or '',
            entities=entity_names,
            category=article.category or 'General',
        )

    async def generate_signals(self) -> Dict[str, Any]:
        """Produce downstream-ready signals for Competitor, Trend, Risk agents."""
        articles = await list_articles(self.db, limit=20)
        events = await list_events(self.db, limit=20)
        trending = await get_trending_topics(self.db)

        high_impact = [
            {'title': a.title, 'source': a.source, 'category': a.category, 'impact_score': a.impact_score}
            for a in articles if (a.impact_score or 0) >= 0.8
        ]
        return {
            'high_impact_articles': high_impact,
            'recent_events': [
                {'event_type': e.event_type, 'title': e.title, 'impact_level': e.impact_level}
                for e in events
            ],
            'trending_entities': trending,
        }


# ─── Legacy functions (keep for main.py backward compatibility) ───────────────

_KEYWORD_MAP = {
    'launch': 'Product Launch', 'launches': 'Product Launch',
    'partnership': 'Partnership', 'partner': 'Partnership',
    'acquisition': 'Acquisition', 'invest': 'Investment', 'funding': 'Investment',
    'announce': 'Market Announcement',
}


def list_news() -> List[Dict[str, Any]]:
    return NEWS_ITEMS


def detect_news_event(headline: str) -> Dict[str, str]:
    text = headline.lower()
    event = next((label for kw, label in _KEYWORD_MAP.items() if kw in text), 'Market Announcement')
    company = 'Unknown'
    category = 'General'
    if 'phonepe' in text:
        company, category = 'PhonePe', 'Credit Scoring' if 'credit' in text else 'Payments'
    elif 'hdfc' in text:
        company, category = 'HDFC Bank', 'Banking'
    elif 'rbi' in text:
        company, category = 'RBI', 'Regulation'
    return {'event': event, 'company': company, 'category': category}
