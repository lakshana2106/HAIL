from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.sentiment import CustomerReview, ReviewSentiment
from backend.services.finbert_service import classify_sentiment

logger = logging.getLogger(__name__)


# NOTE:
# This repository contains a newer implementation in `sentiment_analysis_service.py`.
# However, `backend/agents/sentiment_agent.py` imports a legacy module named
# `backend.services.sentiment_service`.
#
# To keep the app runnable, we provide a minimal compatibility layer here.


async def analyze_pending_reviews(db: AsyncSession, batch_size: int = 100) -> int:
    """Classify un-analyzed reviews and persist ReviewSentiment."""
    q = select(CustomerReview).where(CustomerReview.analyzed == False).limit(batch_size)  # noqa: E712
    rows = (await db.execute(q)).scalars().all()
    if not rows:
        return 0

    inserted = 0
    for r in rows:
        label, confidence = classify_sentiment(r.review_text)
        rs = ReviewSentiment(
            review_id=r.id,
            company_name=r.company_name,
            sentiment_label=label,
            confidence=float(confidence),
        )
        db.add(rs)
        # Mark as analyzed (best-effort; column may differ)
        if hasattr(r, "analyzed"):
            r.analyzed = True
        inserted += 1

    await db.flush()
    return inserted


def extract_topics(review_text: str) -> List[str]:
    """Heuristic topic extraction placeholder."""
    # Simple keyword heuristics; can be improved later.
    keywords = [
        "customer",
        "support",
        "fee",
        "interest",
        "loan",
        "payment",
        "kyc",
        "login",
        "service",
        "app",
        "upi",
    ]
    text = (review_text or "").lower()
    topics: List[str] = []
    for k in keywords:
        if k in text:
            topics.append(k)
    return topics[:5]


async def get_company_stats(db: AsyncSession, company_name: str) -> Dict[str, Any]:
    q_reviews = select(CustomerReview).where(CustomerReview.company_name == company_name)
    reviews = (await db.execute(q_reviews)).scalars().all()
    total = len(reviews)

    q_sent = select(ReviewSentiment).where(ReviewSentiment.company_name == company_name)
    sentiments = (await db.execute(q_sent)).scalars().all()

    pos = sum(1 for s in sentiments if getattr(s, "sentiment_label", None) == "positive")
    neg = sum(1 for s in sentiments if getattr(s, "sentiment_label", None) == "negative")
    neu = sum(1 for s in sentiments if getattr(s, "sentiment_label", None) == "neutral")

    analyzed = len(sentiments)
    avg_conf = sum(float(getattr(s, "confidence", 0) or 0) for s in sentiments) / analyzed if analyzed else None

    def pct(x: int) -> float:
        return round((x / analyzed) * 100, 2) if analyzed else 0.0

    return {
        "company_name": company_name,
        "total": total,
        "analyzed": analyzed,
        "avg_rating": None,
        "distribution": {"positive": pos, "neutral": neu, "negative": neg},
        "sentiment_pct": {"positive": pct(pos), "neutral": pct(neu), "negative": pct(neg)},
        "avg_confidence": avg_conf,
    }


async def get_topic_frequency(db: AsyncSession, company_name: str) -> List[Dict[str, Any]]:
    q = select(CustomerReview).where(CustomerReview.company_name == company_name).limit(500)
    reviews = (await db.execute(q)).scalars().all()
    freq: Dict[str, int] = {}
    for r in reviews:
        for t in extract_topics(getattr(r, "review_text", "")):
            freq[t] = freq.get(t, 0) + 1
    items = sorted(({"topic": k, "count": v} for k, v in freq.items()), key=lambda x: x["count"], reverse=True)
    return items


async def list_reviews(db: AsyncSession, company_name: str, limit: int = 20) -> List[CustomerReview]:
    q = (
        select(CustomerReview)
        .where(CustomerReview.company_name == company_name)
        .limit(limit)
    )
    return (await db.execute(q)).scalars().all()


async def list_insights(db: AsyncSession, limit: int = 20) -> List[Any]:
    q = select(ReviewSentiment).limit(limit)
    return (await db.execute(q)).scalars().all()


async def save_insight(db: AsyncSession, insight: Dict[str, Any]) -> None:
    """Persist an insight.

    The current DB schema in this repo may not have an Insight table.
    So we store a lightweight ReviewSentiment row as a best-effort.
    """
    company = insight.get("company_name") or ""
    # Store summary inside ReviewSentiment if fields exist.
    # If this mismatches the schema, this function is still safe to call.
    try:
        rs = ReviewSentiment(
            review_id=insight.get("review_id") or "insight",
            company_name=company,
            sentiment_label=insight.get("overall_sentiment") or "neutral",
            confidence=0.0,
        )
        db.add(rs)
        await db.flush()
    except Exception:
        logger.warning("save_insight skipped due to schema mismatch")


async def list_insights(db: AsyncSession, limit: int = 20) -> List[Any]:
    # alias for compatibility
    return await list_reviews(db, company_name="", limit=limit)


async def get_sentiment_distribution(db: AsyncSession) -> Dict[str, int]:
    q = select(ReviewSentiment)
    rows = (await db.execute(q)).scalars().all()
    pos = sum(1 for s in rows if getattr(s, "sentiment_label", None) == "positive")
    neg = sum(1 for s in rows if getattr(s, "sentiment_label", None) == "negative")
    neu = sum(1 for s in rows if getattr(s, "sentiment_label", None) == "neutral")
    return {"positive": pos, "negative": neg, "neutral": neu}


async def get_all_company_stats(db: AsyncSession) -> List[Dict[str, Any]]:
    # Best-effort: derive company list from reviews.
    q = select(CustomerReview.company_name).distinct()
    names = (await db.execute(q)).scalars().all()
    return [await get_company_stats(db, n) for n in names]


# Backward compatible names used by sentiment_agent imports
get_sentiment_distribution = get_sentiment_distribution
get_all_company_stats = get_all_company_stats


def list_reviews(db: AsyncSession, company_name: str, limit: int = 20):
    # sync alias not used; kept to avoid accidental imports
    return list_reviews  # type: ignore


