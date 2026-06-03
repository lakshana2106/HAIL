from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.competitor import Competitor, CompetitorEvent, CompetitorProduct

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Competitor CRUD
# ---------------------------------------------------------------------------

async def upsert_competitor(
    db: AsyncSession,
    company_name: str,
    website: str,
    sector: Optional[str] = None,
    description: Optional[str] = None,
) -> Competitor:
    q = select(Competitor).where(Competitor.company_name == company_name)
    comp = (await db.execute(q)).scalar_one_or_none()
    if comp:
        comp.website = website or comp.website
        if sector:
            comp.sector = sector
        if description:
            comp.description = description
    else:
        comp = Competitor(company_name=company_name, website=website, sector=sector, description=description)
        db.add(comp)
        await db.flush()
    return comp


async def get_competitor(db: AsyncSession, competitor_id: str) -> Optional[Competitor]:
    return (await db.execute(select(Competitor).where(Competitor.id == competitor_id))).scalar_one_or_none()


async def list_competitors_db(db: AsyncSession) -> List[Competitor]:
    return (await db.execute(select(Competitor).order_by(Competitor.company_name))).scalars().all()


# ---------------------------------------------------------------------------
# Change Detection + Product Upsert
# ---------------------------------------------------------------------------

def _features_changed(old: Any, new: Any) -> bool:
    if old is None and new is None:
        return False
    if old is None or new is None:
        return True
    old_set = set(old) if isinstance(old, list) else {str(old)}
    new_set = set(new) if isinstance(new, list) else {str(new)}
    return old_set != new_set


def _detect_changes(
    existing: Optional[CompetitorProduct],
    incoming: Dict[str, Any],
) -> List[Tuple[str, str]]:
    """Return list of (event_type, description) for detected changes."""
    if existing is None:
        return [('new_product', f"New product detected: {incoming.get('product_name')}")]

    events: List[Tuple[str, str]] = []
    old_rate = existing.interest_rate
    new_rate = incoming.get('interest_rate')
    if new_rate is not None and old_rate is not None and abs(new_rate - old_rate) >= 0.05:
        direction = 'increased' if new_rate > old_rate else 'decreased'
        events.append((
            'pricing_change',
            f"{existing.product_name}: interest rate {direction} from {old_rate}% to {new_rate}%",
        ))

    if _features_changed(existing.features, incoming.get('features')):
        events.append(('feature_addition', f"{existing.product_name}: features updated"))

    return events


async def upsert_products(
    db: AsyncSession,
    competitor_id: Any,
    products: List[Dict[str, Any]],
    competitor_name: str,
) -> Tuple[List[CompetitorProduct], List[CompetitorEvent]]:
    """Upsert scraped products and return (products, new_events)."""
    existing_rows = (
        await db.execute(
            select(CompetitorProduct).where(CompetitorProduct.competitor_id == competitor_id)
        )
    ).scalars().all()
    existing_map = {p.product_name: p for p in existing_rows}
    incoming_names = {p['product_name'] for p in products if p.get('product_name')}

    out_products: List[CompetitorProduct] = []
    new_events: List[CompetitorEvent] = []

    for p in products:
        name = (p.get('product_name') or '').strip()
        if not name:
            continue
        existing = existing_map.get(name)
        changes = _detect_changes(existing, p)

        for event_type, event_desc in changes:
            ev = CompetitorEvent(
                competitor_id=competitor_id,
                event_type=event_type,
                title=f"[{competitor_name}] {event_desc}",
                description=event_desc,
            )
            db.add(ev)
            new_events.append(ev)

        if existing:
            if p.get('features') is not None:
                existing.features = p['features']
            if p.get('pricing_info') is not None:
                existing.pricing_info = p['pricing_info']
            if p.get('interest_rate') is not None:
                existing.interest_rate = p['interest_rate']
            existing.last_updated = datetime.utcnow()
            out_products.append(existing)
        else:
            new_p = CompetitorProduct(
                competitor_id=competitor_id,
                product_name=name,
                category=p.get('category'),
                interest_rate=p.get('interest_rate'),
                pricing_info=p.get('pricing_info'),
                features=p.get('features'),
            )
            db.add(new_p)
            await db.flush()
            out_products.append(new_p)

    # Detect removed products
    for name, prod in existing_map.items():
        if name not in incoming_names:
            ev = CompetitorEvent(
                competitor_id=competitor_id,
                event_type='product_removal',
                title=f"[{competitor_name}] Product removed: {name}",
                description=f"Product '{name}' no longer detected on competitor site.",
            )
            db.add(ev)
            new_events.append(ev)

    await db.flush()
    return out_products, new_events


# ---------------------------------------------------------------------------
# Events
# ---------------------------------------------------------------------------

async def record_event(
    db: AsyncSession,
    competitor_id: Any,
    event_type: str,
    title: str,
    description: Optional[str] = None,
) -> CompetitorEvent:
    ev = CompetitorEvent(competitor_id=competitor_id, event_type=event_type, title=title, description=description)
    db.add(ev)
    await db.flush()
    return ev


async def list_events(
    db: AsyncSession,
    competitor_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> List[CompetitorEvent]:
    q = select(CompetitorEvent).order_by(CompetitorEvent.detected_at.desc())
    if competitor_id:
        q = q.where(CompetitorEvent.competitor_id == competitor_id)
    q = q.limit(limit).offset(offset)
    return (await db.execute(q)).scalars().all()
