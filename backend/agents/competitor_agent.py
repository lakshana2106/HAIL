from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.competitor import Competitor, CompetitorProduct
from backend.services.competitor_scraper import scrape_competitor_products
from backend.services.competitor_service import (
    list_events,
    record_event,
    upsert_competitor,
    upsert_products,
)
from backend.services.competitor_analysis_service import generate_competitor_analysis

logger = logging.getLogger(__name__)


class CompetitorAgent:
    """LangGraph-ready Competitor Intelligence Agent."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run(
        self,
        company_name: str,
        website: str,
        sector: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        comp = await upsert_competitor(self.db, company_name, website, sector=sector, description=description)
        scraped = await self.scrape(company_name, website)
        products, new_events = await upsert_products(self.db, comp.id, scraped, company_name)
        await self.db.commit()
        return {
            'company': comp.company_name,
            'products_found': len(products),
            'events_generated': len(new_events),
            'products': [p.product_name for p in products],
        }

    async def scrape(self, company_name: str, website: str) -> List[Dict[str, Any]]:
        return scrape_competitor_products(company_name, website)

    async def detect_changes(self) -> List[Dict[str, Any]]:
        events = await list_events(self.db)
        return [
            {
                'id': str(e.id),
                'competitor_id': str(e.competitor_id),
                'event_type': e.event_type,
                'title': e.title,
                'description': e.description,
                'detected_at': e.detected_at.isoformat() if e.detected_at else None,
            }
            for e in events
        ]

    async def analyze(self, competitor_id: str) -> Dict[str, Any]:
        comp = (
            await self.db.execute(select(Competitor).where(Competitor.id == competitor_id))
        ).scalar_one_or_none()
        if not comp:
            return {'error': 'competitor not found'}

        products = (
            await self.db.execute(
                select(CompetitorProduct).where(CompetitorProduct.competitor_id == competitor_id)
            )
        ).scalars().all()

        events = await list_events(self.db, competitor_id=competitor_id)

        prod_list = [
            {'product_name': p.product_name, 'features': p.features, 'pricing_info': p.pricing_info, 'interest_rate': p.interest_rate}
            for p in products
        ]
        ev_list = [
            {'title': e.title, 'description': e.description, 'event_type': e.event_type}
            for e in events
        ]
        return generate_competitor_analysis(comp.company_name, prod_list, ev_list)

    async def generate_recommendations(self, competitor_id: str) -> Dict[str, Any]:
        return await self.analyze(competitor_id)
