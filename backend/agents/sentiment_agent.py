from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.data.sample_data import REVIEWS
from backend.models.sentiment import CustomerReview, ReviewSentiment
from backend.services.finbert_service import classify_sentiment
from backend.services.review_ingestion_service import ingest_reviews
from backend.services.sentiment_service import (
    analyze_pending_reviews,
    extract_topics,
    get_company_stats,
    get_topic_frequency,
    list_insights,
    list_reviews as db_list_reviews,
    save_insight,
)
from backend.services.sentiment_analysis_service import generate_insight

logger = logging.getLogger(__name__)


class SentimentAgent:
    """LangGraph-ready Customer Sentiment Intelligence Agent."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run(self, company_name: Optional[str] = None) -> Dict[str, Any]:
        """Full pipeline: analyze pending → generate insight if company specified."""
        processed = await self.analyze_sentiment()
        result: Dict[str, Any] = {'processed': processed}
        if company_name:
            insight = await self.generate_insights(company_name)
            result['insight'] = insight
        return result

    async def ingest_reviews(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        inserted, skipped = await ingest_reviews(self.db, records)
        await self.db.commit()
        return {'inserted': inserted, 'skipped': skipped}

    async def analyze_sentiment(self, batch_size: int = 100) -> int:
        """Run FinBERT on all pending (unanalyzed) reviews."""
        processed = await analyze_pending_reviews(self.db, batch_size=batch_size)
        if processed:
            await self.db.commit()
        return processed

    async def extract_topics(self, review_id: str) -> List[str]:
        review = (
            await self.db.execute(select(CustomerReview).where(CustomerReview.id == review_id))
        ).scalar_one_or_none()
        if not review:
            return []
        return extract_topics(review.review_text)

    async def generate_insights(self, company_name: str) -> Dict[str, Any]:
        stats = await get_company_stats(self.db, company_name)
        topic_freq = await get_topic_frequency(self.db, company_name)

        # Fetch sample reviews for context
        reviews = await db_list_reviews(self.db, company_name=company_name, limit=20)
        sample_texts = [r.review_text for r in reviews]

        insight = generate_insight(company_name, stats, topic_freq, sample_texts)
        insight['review_count'] = str(stats.get('total', 0))

        await save_insight(self.db, insight)
        await self.db.commit()
        return insight

    async def get_signals(self) -> Dict[str, Any]:
        """Downstream-ready signals for Trend, Risk, and Executive Report agents."""
        from backend.services.sentiment_service import get_all_company_stats, get_sentiment_distribution
        all_stats = await get_all_company_stats(self.db)
        dist = await get_sentiment_distribution(self.db)
        high_neg = [s for s in all_stats if (s.get('sentiment_pct') or {}).get('negative', 0) > 40]
        return {
            'overall_distribution': dist,
            'company_stats': all_stats,
            'high_negative_companies': [s['company_name'] for s in high_neg],
        }


# ─── Legacy functions (backward-compatible with main.py) ─────────────────────

_TOPIC_MAP = {
    'upi': 'UPI Reliability',
    'payment': 'Payments',
    'loan': 'Loans',
    'support': 'Customer Support',
    'kyc': 'Onboarding',
    'login': 'App Reliability',
}


def list_reviews() -> List[Dict[str, Any]]:
    return REVIEWS


def analyze_review(review_text: str) -> Dict[str, Any]:
    label, confidence = classify_sentiment(review_text)
    topics = extract_topics(review_text)
    topic = topics[0] if topics else 'General'
    return {'sentiment': label, 'confidence': confidence, 'topic': topic}


def sentiment_summary() -> Dict[str, int]:
    return {'positive': 68, 'neutral': 20, 'negative': 12}
