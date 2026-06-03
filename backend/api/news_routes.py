from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.agents.news_agent import NewsAgent
from backend.db.database import get_db
from backend.models.news import NewsEntity, NewsEvent
from backend.schemas.news_schema import (
    NewsAnalysisOut,
    NewsAnalysisRequest,
    NewsArticleIngest,
    NewsArticleOut,
    NewsEntityOut,
    NewsEventOut,
    NewsSyncResult,
    SourceStatOut,
    TrendingTopicOut,
)
from backend.services.news_service import (
    bulk_insert_articles,
    get_source_stats,
    get_trending_topics,
    list_articles,
    list_events,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=['news'])


@router.post('/news/sync', response_model=NewsSyncResult)
async def sync_news(db: AsyncSession = Depends(get_db)):
    """Collect from all RSS/HTML sources, deduplicate, persist."""
    agent = NewsAgent(db)
    result = await agent.run()
    return result


@router.post('/news/ingest', response_model=Dict[str, Any])
async def ingest_article(payload: NewsArticleIngest, db: AsyncSession = Depends(get_db)):
    """Manually ingest a single article."""
    inserted, skipped = await bulk_insert_articles(db, [payload.model_dump()])
    return {'inserted': inserted, 'skipped': skipped}


# NOTE: fixed routes MUST come before /news/{id}
@router.get('/news/events', response_model=List[NewsEventOut])
async def get_news_events(
    event_type: Optional[str] = Query(default=None),
    impact_level: Optional[str] = Query(default=None),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0),
    db: AsyncSession = Depends(get_db),
):
    events = await list_events(db, event_type=event_type, impact_level=impact_level, limit=limit, offset=offset)
    return [
        NewsEventOut(
            id=str(e.id),
            article_id=str(e.article_id),
            event_type=e.event_type,
            title=e.title,
            summary=e.summary,
            impact_level=e.impact_level,
            detected_at=e.detected_at,
        )
        for e in events
    ]


@router.get('/news/stats', response_model=List[SourceStatOut])
async def get_news_stats(db: AsyncSession = Depends(get_db)):
    return await get_source_stats(db)


@router.get('/news/trending', response_model=List[TrendingTopicOut])
async def get_trending(limit: int = Query(default=10, le=50), db: AsyncSession = Depends(get_db)):
    return await get_trending_topics(db, limit=limit)


@router.post('/news/analyze', response_model=NewsAnalysisOut)
async def analyze_news(payload: NewsAnalysisRequest, db: AsyncSession = Depends(get_db)):
    agent = NewsAgent(db)
    result = await agent.analyze(payload.article_id)
    if 'error' in result:
        raise HTTPException(status_code=404, detail=result['error'])
    return result


@router.post('/news/signals', response_model=Dict[str, Any])
async def get_signals(db: AsyncSession = Depends(get_db)):
    """Downstream-ready signals for Competitor, Trend, Risk agents."""
    agent = NewsAgent(db)
    return await agent.generate_signals()


@router.get('/news', response_model=List[NewsArticleOut])
async def get_news(
    category: Optional[str] = Query(default=None),
    source: Optional[str] = Query(default=None),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0),
    db: AsyncSession = Depends(get_db),
):
    articles = await list_articles(db, category=category, source=source, limit=limit, offset=offset)
    result = []
    for a in articles:
        ents = (await db.execute(select(NewsEntity).where(NewsEntity.article_id == a.id))).scalars().all()
        evts = (await db.execute(select(NewsEvent).where(NewsEvent.article_id == a.id))).scalars().all()
        result.append(
            NewsArticleOut(
                id=str(a.id),
                title=a.title,
                source=a.source,
                url=a.url,
                content=a.content,
                published_date=a.published_date,
                category=a.category,
                sentiment=a.sentiment,
                impact_score=a.impact_score,
                created_at=a.created_at,
                entities=[NewsEntityOut(id=str(e.id), entity_name=e.entity_name, entity_type=e.entity_type) for e in ents],
                events=[NewsEventOut(id=str(ev.id), article_id=str(ev.article_id), event_type=ev.event_type, title=ev.title, summary=ev.summary, impact_level=ev.impact_level, detected_at=ev.detected_at) for ev in evts],
            )
        )
    return result


@router.get('/news/{article_id}', response_model=NewsArticleOut)
async def get_news_article(article_id: str, db: AsyncSession = Depends(get_db)):
    from backend.services.news_service import get_article
    article = await get_article(db, article_id)
    if not article:
        raise HTTPException(status_code=404, detail='Article not found')
    ents = (await db.execute(select(NewsEntity).where(NewsEntity.article_id == article.id))).scalars().all()
    evts = (await db.execute(select(NewsEvent).where(NewsEvent.article_id == article.id))).scalars().all()
    return NewsArticleOut(
        id=str(article.id),
        title=article.title,
        source=article.source,
        url=article.url,
        content=article.content,
        published_date=article.published_date,
        category=article.category,
        sentiment=article.sentiment,
        impact_score=article.impact_score,
        created_at=article.created_at,
        entities=[NewsEntityOut(id=str(e.id), entity_name=e.entity_name, entity_type=e.entity_type) for e in ents],
        events=[NewsEventOut(id=str(ev.id), article_id=str(ev.article_id), event_type=ev.event_type, title=ev.title, summary=ev.summary, impact_level=ev.impact_level, detected_at=ev.detected_at) for ev in evts],
    )
