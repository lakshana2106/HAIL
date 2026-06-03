from __future__ import annotations

from typing import Optional, Dict, Any
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from backend.services.regulatory_service import analyze as service_analyze
from backend.data.sample_data import REGULATORY_UPDATES

logger = logging.getLogger(__name__)


def list_regulatory_updates() -> list[dict[str, Any]]:
    return REGULATORY_UPDATES


def compliance_action(title: str) -> dict[str, Any]:
    lowered = title.lower()
    if 'kyc' in lowered:
        return {
            'affected_departments': ['Customer Onboarding', 'Compliance', 'Operations'],
            'required_action': 'Update KYC workflow',
        }
    if 'digital lending' in lowered:
        return {
            'affected_departments': ['Product', 'Engineering', 'Risk'],
            'required_action': 'Review lending disclosure flow',
        }
    return {
        'affected_departments': ['Compliance'],
        'required_action': 'Review regulatory requirements',
    }


class RegulatoryAgent:
    """Regulatory Intelligence Agent.

    Methods:
    - run(payload): orchestrates an analyze request
    - analyze(query/document_id): returns analysis
    - generate_recommendations(context, query): helper for recommendations
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def run(self, query: Optional[str] = None, document_id: Optional[str] = None) -> Dict[str, Any]:
        logger.info('Running regulatory analysis for query=%s document_id=%s', query, document_id)
        return await service_analyze(self.db, query=query, document_id=document_id)

    async def analyze(self, query: str) -> Dict[str, Any]:
        return await self.run(query=query)

    async def generate_recommendations(self, context: str, query: Optional[str] = None) -> Dict[str, Any]:
        # This is a convenience wrapper for future LangGraph integration
        return await service_analyze(self.db, query=query)
