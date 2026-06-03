from __future__ import annotations

import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.news import NewsArticle, NewsEntity, NewsEvent

logger = logging.getLogger(__name__)

# ─── Classification tables ───────────────────────────────────────────────────

_CATEGORY_RULES: List[Tuple[str, List[str]]] = [
    ('Product Launch',      ['launch', 'launches', 'unveil', 'introduce', 'new product', 'rolls out']),
    ('Partnership',         ['partner', 'partnership', 'collaboration', 'tie-up', 'joint venture', 'alliance']),
    ('Acquisition',         ['acqui', 'merger', 'takeover', 'buyout', 'acquired']),
    ('Funding Round',       ['funding', 'raises', 'series a', 'series b', 'series c', 'investment round', 'valuation']),
    ('Regulation',          ['rbi', 'sebi', 'irdai', 'circular', 'guideline', 'regulation', 'compliance', 'kyc', 'norms']),
    ('Security Incident',   ['breach', 'hack', 'fraud', 'cyber', 'scam', 'phishing', 'attack', 'vulnerability']),
    ('Market Expansion',    ['expand', 'expansion', 'enter', 'new market', 'foray', 'launch in']),
]

_SENTIMENT_POS = ['launch', 'partner', 'profit', 'growth', 'expand', 'success', 'win', 'award', 'raises', 'invest']
_SENTIMENT_NEG = ['fraud', 'breach', 'hack', 'loss', 'penalty', 'fine', 'fail', 'scam', 'risk', 'issue', 'concern', 'decline']

# entity_name → entity_type
_KNOWN_ENTITIES: Dict[str, str] = {
    'HDFC Bank': 'Bank', 'ICICI Bank': 'Bank', 'Axis Bank': 'Bank',
    'SBI': 'Bank', 'State Bank of India': 'Bank',
    'Kotak Mahindra Bank': 'Bank', 'Kotak': 'Bank',
    'Yes Bank': 'Bank', 'IndusInd Bank': 'Bank', 'Bank of Baroda': 'Bank',
    'PaytmPayments Bank': 'Bank',
    'PhonePe': 'FinTech', 'Paytm': 'FinTech', 'Razorpay': 'FinTech',
    'CRED': 'FinTech', 'BharatPe': 'FinTech', 'Slice': 'FinTech',
    'Pine Labs': 'FinTech', 'Groww': 'FinTech', 'Zerodha': 'FinTech',
    'RBI': 'Regulation', 'SEBI': 'Regulation', 'IRDAI': 'Regulation',
    'NPCI': 'Organization', 'NABARD': 'Organization',
    'UPI': 'Technology', 'CBDC': 'Technology', 'FASTag': 'Technology',
    'AePS': 'Technology', 'IMPS': 'Technology', 'NEFT': 'Technology',
    'Open Banking': 'Technology', 'AI': 'Technology',
}

_EVENT_RULES: List[Tuple[str, List[str]]] = [
    ('Product Launch',    ['launch', 'launches', 'unveiled', 'introduces', 'rolls out', 'debuts']),
    ('Partnership',       ['partner', 'partnership', 'collaboration', 'signed mou', 'alliance', 'tie-up']),
    ('Acquisition',       ['acquires', 'acquired', 'merger', 'takeover', 'buyout']),
    ('Funding Round',     ['raises', 'funding round', 'series', 'investment', '$', '₹', 'crore', 'million']),
    ('Regulation',        ['rbi circular', 'rbi guideline', 'sebi notice', 'irdai directive', 'compliance', 'kyc norms']),
    ('Security Incident', ['data breach', 'cyber attack', 'hacked', 'phishing', 'fraud alert']),
    ('Market Expansion',  ['expands to', 'enters', 'new market', 'foray into', 'launch in']),
]

_IMPACT_HIGH_TRIGGERS = ['rbi', 'sebi', 'regulation', 'breach', 'hack', 'fraud', 'acquisition', 'merger']
_IMPACT_LOW_TRIGGERS  = ['minor', 'small', 'pilot', 'test', 'trial']


# ─── Classification helpers ──────────────────────────────────────────────────

def classify_article(title: str, content: str) -> Tuple[str, str, float]:
    """Returns (category, sentiment, impact_score)."""
    text = f'{title} {content}'.lower()

    category = 'General'
    for cat, keywords in _CATEGORY_RULES:
        if any(kw in text for kw in keywords):
            category = cat
            break

    pos = sum(1 for w in _SENTIMENT_POS if w in text)
    neg = sum(1 for w in _SENTIMENT_NEG if w in text)
    sentiment = 'positive' if pos > neg else ('negative' if neg > pos else 'neutral')

    base = 0.5
    if any(t in text for t in _IMPACT_HIGH_TRIGGERS):
        base += 0.3
    if category in ('Regulation', 'Security Incident', 'Acquisition'):
        base += 0.1
    if any(t in text for t in _IMPACT_LOW_TRIGGERS):
        base -= 0.15
    impact_score = round(min(max(base, 0.1), 1.0), 2)

    return category, sentiment, impact_score


def extract_entities(title: str, content: str) -> List[Dict[str, str]]:
    text = f'{title} {content}'
    found: Dict[str, str] = {}
    for name, etype in _KNOWN_ENTITIES.items():
        if re.search(re.escape(name), text, re.IGNORECASE):
            found[name] = etype
    return [{'entity_name': k, 'entity_type': v} for k, v in found.items()]


def detect_events(title: str, content: str) -> List[Dict[str, str]]:
    text = f'{title} {content}'.lower()
    events: List[Dict[str, str]] = []
    for etype, keywords in _EVENT_RULES:
        if any(kw in text for kw in keywords):
            impact = 'High' if any(t in text for t in _IMPACT_HIGH_TRIGGERS) else 'Medium'
            events.append({
                'event_type': etype,
                'title': f'[{etype}] {title[:200]}',
                'summary': content[:400] if content else title,
                'impact_level': impact,
            })
    return events


# ─── DB helpers ──────────────────────────────────────────────────────────────

async def article_exists(db: AsyncSession, url: str, content_hash: str) -> bool:
    q = select(func.count()).select_from(NewsArticle).where(
        (NewsArticle.url == url) | (NewsArticle.content_hash == content_hash)
    )
    count = (await db.execute(q)).scalar_one()
    return count > 0


async def insert_article(db: AsyncSession, data: Dict[str, Any]) -> Optional[NewsArticle]:
    url = data.get('url', '')
    ch  = data.get('content_hash', '')
    if url or ch:
        if await article_exists(db, url, ch):
            return None

    title   = data.get('title', '')
    content = data.get('content', '')
    category_hint = data.get('category_hint', '')
    category, sentiment, impact_score = classify_article(title, f'{content} {category_hint}')

    article = NewsArticle(
        title=title,
        source=data.get('source'),
        url=url or None,
        content=content,
        content_hash=ch or None,
        published_date=data.get('published_date'),
        category=category,
        sentiment=sentiment,
        impact_score=impact_score,
    )
    db.add(article)
    await db.flush()

    for ent in extract_entities(title, content):
        db.add(NewsEntity(article_id=article.id, **ent))

    for ev in detect_events(title, content):
        db.add(NewsEvent(article_id=article.id, **ev))

    await db.flush()
    return article


async def bulk_insert_articles(db: AsyncSession, items: List[Dict[str, Any]]) -> Tuple[int, int]:
    inserted = skipped = 0
    for item in items:
        result = await insert_article(db, item)
        if result:
            inserted += 1
        else:
            skipped += 1
    await db.commit()
    return inserted, skipped


async def list_articles(
    db: AsyncSession,
    category: Optional[str] = None,
    source: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> List[NewsArticle]:
    q = select(NewsArticle).order_by(NewsArticle.published_date.desc().nullslast(), NewsArticle.created_at.desc())
    if category:
        q = q.where(NewsArticle.category == category)
    if source:
        q = q.where(NewsArticle.source == source)
    q = q.limit(limit).offset(offset)
    return (await db.execute(q)).scalars().all()


async def get_article(db: AsyncSession, article_id: str) -> Optional[NewsArticle]:
    return (await db.execute(select(NewsArticle).where(NewsArticle.id == article_id))).scalar_one_or_none()


async def list_events(
    db: AsyncSession,
    event_type: Optional[str] = None,
    impact_level: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> List[NewsEvent]:
    q = select(NewsEvent).order_by(NewsEvent.detected_at.desc())
    if event_type:
        q = q.where(NewsEvent.event_type == event_type)
    if impact_level:
        q = q.where(NewsEvent.impact_level == impact_level)
    q = q.limit(limit).offset(offset)
    return (await db.execute(q)).scalars().all()


async def get_source_stats(db: AsyncSession) -> List[Dict[str, Any]]:
    q = select(NewsArticle.source, func.count(NewsArticle.id).label('count')).group_by(NewsArticle.source)
    rows = (await db.execute(q)).all()
    return [{'source': r.source, 'count': r.count} for r in rows]


async def get_trending_topics(db: AsyncSession, limit: int = 10) -> List[Dict[str, Any]]:
    q = (
        select(NewsEntity.entity_name, NewsEntity.entity_type, func.count(NewsEntity.id).label('mentions'))
        .group_by(NewsEntity.entity_name, NewsEntity.entity_type)
        .order_by(func.count(NewsEntity.id).desc())
        .limit(limit)
    )
    rows = (await db.execute(q)).all()
    return [{'entity': r.entity_name, 'type': r.entity_type, 'mentions': r.mentions} for r in rows]
