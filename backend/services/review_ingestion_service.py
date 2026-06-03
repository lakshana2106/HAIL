from __future__ import annotations

import hashlib
import io
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.sentiment import CustomerReview

logger = logging.getLogger(__name__)

# Required CSV columns → internal field
_CSV_COLUMN_MAP = {
    'review_text': ['review_text', 'review', 'text', 'body', 'comment'],
    'company_name': ['company_name', 'company', 'app', 'app_name'],
    'source':       ['source', 'platform', 'store'],
    'rating':       ['rating', 'stars', 'score'],
    'review_date':  ['review_date', 'date', 'created_at', 'timestamp'],
}

_TARGET_COMPANIES = {
    'hdfc bank', 'icici bank', 'axis bank', 'sbi', 'state bank of india',
    'kotak', 'kotak mahindra bank', 'paytm', 'phonepe', 'razorpay', 'cred',
}


def _review_hash(company: str, text: str) -> str:
    raw = f'{company.lower().strip()}|{text.strip()[:400].lower()}'
    return hashlib.sha256(raw.encode()).hexdigest()


def _resolve_column(df_columns: List[str], candidates: List[str]) -> Optional[str]:
    lowered = [c.lower().strip() for c in df_columns]
    for cand in candidates:
        if cand in lowered:
            return df_columns[lowered.index(cand)]
    return None


def parse_csv(file_bytes: bytes, default_source: str = 'CSV') -> List[Dict[str, Any]]:
    """Parse CSV bytes into list of review dicts. Returns [] on parse failure."""
    try:
        import pandas as pd  # type: ignore
    except ImportError:
        logger.error('pandas not installed — CSV upload unavailable')
        return []

    try:
        df = pd.read_csv(io.BytesIO(file_bytes), dtype=str)
    except Exception as exc:
        logger.warning('CSV parse error: %s', exc)
        return []

    cols = list(df.columns)
    field_map: Dict[str, Optional[str]] = {
        field: _resolve_column(cols, candidates)
        for field, candidates in _CSV_COLUMN_MAP.items()
    }

    if not field_map['review_text']:
        logger.warning('CSV missing review_text column — columns found: %s', cols)
        return []

    records: List[Dict[str, Any]] = []
    for _, row in df.iterrows():
        text_col = field_map['review_text']
        text = str(row.get(text_col, '')).strip() if text_col else ''
        if not text or text == 'nan':
            continue

        company_col = field_map['company_name']
        company = str(row.get(company_col, 'Unknown')).strip() if company_col else 'Unknown'
        if company == 'nan':
            company = 'Unknown'

        source_col = field_map['source']
        source = str(row.get(source_col, default_source)).strip() if source_col else default_source
        if source == 'nan':
            source = default_source

        rating_col = field_map['rating']
        rating: Optional[float] = None
        if rating_col:
            try:
                rating = float(row.get(rating_col, ''))
            except (ValueError, TypeError):
                pass

        date_col = field_map['review_date']
        review_date: Optional[datetime] = None
        if date_col:
            raw_date = str(row.get(date_col, '')).strip()
            if raw_date and raw_date != 'nan':
                try:
                    import pandas as pd  # noqa: F811
                    review_date = pd.to_datetime(raw_date, errors='coerce')
                    if hasattr(review_date, 'to_pydatetime'):
                        review_date = review_date.to_pydatetime()
                    if review_date is not None and str(review_date) == 'NaT':
                        review_date = None
                except Exception:
                    pass

        records.append({
            'company_name': company,
            'source': source,
            'rating': rating,
            'review_text': text,
            'review_date': review_date,
            'review_hash': _review_hash(company, text),
        })

    logger.info('Parsed %d records from CSV', len(records))
    return records


async def review_exists(db: AsyncSession, review_hash: str) -> bool:
    q = select(func.count()).select_from(CustomerReview).where(CustomerReview.review_hash == review_hash)
    return (await db.execute(q)).scalar_one() > 0


async def ingest_reviews(
    db: AsyncSession,
    records: List[Dict[str, Any]],
) -> Tuple[int, int]:
    """Insert records, skipping duplicates. Returns (inserted, skipped)."""
    inserted = skipped = 0
    for rec in records:
        rh = rec.get('review_hash') or _review_hash(rec.get('company_name', ''), rec.get('review_text', ''))
        if await review_exists(db, rh):
            skipped += 1
            continue
        review = CustomerReview(
            company_name=rec.get('company_name', 'Unknown'),
            source=rec.get('source', 'Manual'),
            rating=rec.get('rating'),
            review_text=rec['review_text'],
            review_hash=rh,
            review_date=rec.get('review_date'),
        )
        db.add(review)
        inserted += 1

    if inserted:
        await db.flush()
    return inserted, skipped
