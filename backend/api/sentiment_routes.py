from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.agents.sentiment_agent import SentimentAgent
from backend.db.database import get_db
from backend.models.sentiment import ReviewSentiment
from backend.schemas.sentiment_schema import (
    AnalyzeRequest,
    BatchAnalyzeResult,
    CompanyStatsOut,
    CustomerReviewOut,
    ReviewSentimentOut,
    ReviewIngest,
    SentimentInsightOut,
    TopicCount,
    UploadResult,
)
from backend.services.review_ingestion_service import ingest_reviews, parse_csv
from backend.services.sentiment_service import (
    get_all_company_stats,
    get_company_stats,
    get_sentiment_distribution,
    get_topic_frequency,
    list_insights,
    list_reviews,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=['sentiment'])


@router.post('/sentiment/upload', response_model=UploadResult)
async def upload_reviews(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload a CSV file of customer reviews. Auto-deduplicates on import."""
    contents = await file.read()
    records = parse_csv(contents, default_source='CSV')
    if not records:
        raise HTTPException(status_code=422, detail='No valid rows parsed from CSV. Ensure a review_text column exists.')
    inserted, skipped = await ingest_reviews(db, records)
    await db.commit()
    return UploadResult(inserted=inserted, skipped=skipped, total_parsed=len(records))


@router.post('/sentiment/ingest', response_model=UploadResult)
async def ingest_single(payload: ReviewIngest, db: AsyncSession = Depends(get_db)):
    """Manually ingest a single review."""
    agent = SentimentAgent(db)
    result = await agent.ingest_reviews([payload.model_dump()])
    return UploadResult(inserted=result['inserted'], skipped=result['skipped'], total_parsed=1)


@router.post('/sentiment/analyze', response_model=BatchAnalyzeResult)
async def run_analysis(db: AsyncSession = Depends(get_db)):
    """Run FinBERT sentiment analysis on all pending (unanalyzed) reviews."""
    agent = SentimentAgent(db)
    processed = await agent.analyze_sentiment(batch_size=200)
    return BatchAnalyzeResult(processed=processed)


# NOTE: Fixed-path routes MUST come before /sentiment/company/{company_name}
@router.get('/sentiment/insights', response_model=List[SentimentInsightOut])
async def get_insights(
    company_name: Optional[str] = Query(default=None),
    limit: int = Query(default=20, le=100),
    db: AsyncSession = Depends(get_db),
):
    rows = await list_insights(db, company_name=company_name, limit=limit)
    return [
        SentimentInsightOut(
            id=str(r.id),
            company_name=r.company_name,
            summary=r.summary,
            overall_sentiment=r.overall_sentiment,
            positive_themes=r.positive_themes,
            negative_themes=r.negative_themes,
            emerging_issues=r.emerging_issues,
            recommendations=r.recommendations,
            review_count=r.review_count,
            generated_at=r.generated_at,
        )
        for r in rows
    ]


@router.post('/sentiment/insights/generate', response_model=Dict[str, Any])
async def generate_insight_for_company(payload: AnalyzeRequest, db: AsyncSession = Depends(get_db)):
    """Generate and persist a Gemini-powered insight for a company."""
    agent = SentimentAgent(db)
    result = await agent.generate_insights(payload.company_name)
    return result


@router.get('/sentiment/distribution', response_model=Dict[str, Any])
async def sentiment_distribution(
    company_name: Optional[str] = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    return await get_sentiment_distribution(db, company_name=company_name)


@router.get('/sentiment/topics', response_model=List[TopicCount])
async def topic_frequency(
    company_name: Optional[str] = Query(default=None),
    limit: int = Query(default=20, le=50),
    db: AsyncSession = Depends(get_db),
):
    rows = await get_topic_frequency(db, company_name=company_name)
    return rows[:limit]


@router.get('/sentiment/stats', response_model=List[CompanyStatsOut])
async def all_company_stats(db: AsyncSession = Depends(get_db)):
    """Aggregated sentiment stats for all companies — dashboard ready."""
    return await get_all_company_stats(db)


@router.get('/sentiment/signals', response_model=Dict[str, Any])
async def sentiment_signals(db: AsyncSession = Depends(get_db)):
    """Downstream signals for Trend, Risk, and Executive Report agents."""
    agent = SentimentAgent(db)
    return await agent.get_signals()


@router.get('/sentiment/reviews', response_model=List[CustomerReviewOut])
async def get_reviews(
    company_name: Optional[str] = Query(default=None),
    sentiment: Optional[str] = Query(default=None),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0),
    db: AsyncSession = Depends(get_db),
):
    reviews = await list_reviews(db, company_name=company_name, sentiment=sentiment, limit=limit, offset=offset)
    result = []
    for r in reviews:
        sent_row = (
            await db.execute(select(ReviewSentiment).where(ReviewSentiment.review_id == r.id))
        ).scalar_one_or_none()
        result.append(CustomerReviewOut(
            id=str(r.id),
            company_name=r.company_name,
            source=r.source,
            rating=r.rating,
            review_text=r.review_text,
            review_date=r.review_date,
            created_at=r.created_at,
            sentiment=ReviewSentimentOut(
                id=str(sent_row.id),
                sentiment=sent_row.sentiment,
                confidence_score=sent_row.confidence_score,
                detected_topics=sent_row.detected_topics,
                created_at=sent_row.created_at,
            ) if sent_row else None,
        ))
    return result


# This route MUST be last — it catches any string after /sentiment/company/
@router.get('/sentiment/company/{company_name}', response_model=CompanyStatsOut)
async def company_stats(company_name: str, db: AsyncSession = Depends(get_db)):
    stats = await get_company_stats(db, company_name)
    if not stats.get('total'):
        raise HTTPException(status_code=404, detail=f'No reviews found for {company_name}')
    return CompanyStatsOut(
        company_name=stats['company_name'],
        total=stats['total'],
        analyzed=stats.get('analyzed', 0),
        distribution=stats.get('distribution'),
        sentiment_pct=stats.get('sentiment_pct'),
        avg_rating=stats.get('avg_rating'),
        top_topics=[TopicCount(**t) for t in stats.get('top_topics', [])],
    )
