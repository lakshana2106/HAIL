from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from backend.services.executive_report_service import collect_report_signals
from backend.services.report_generation_service import generate_executive_report_with_gemini

logger = logging.getLogger(__name__)


class ExecutiveReportAgent:
    """Executive Report Agent (LangGraph-compatible).

    Methods:
      - run(): full pipeline
      - collect_signals(): gather live DB data
      - generate_report(): Gemini synthesis
      - generate_recommendations(): embedded in report synthesis (kept for API parity)
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run(self, *, title: str, report_type: str = 'Executive', include_opportunities: bool = True, include_recommendations: bool = True) -> Dict[str, Any]:
        logger.info('ExecutiveReportAgent.run start title=%s type=%s', title, report_type)
        signals = await self.collect_signals()
        report_payload = await self.generate_report(
            title=title,
            report_type=report_type,
            signals=signals,
            include_opportunities=include_opportunities,
            include_recommendations=include_recommendations,
        )
        # generate_recommendations kept for future orchestration
        return {
            'signals_used': signals,
            'report_payload': report_payload,
        }

    async def collect_signals(self) -> Dict[str, Any]:
        return await collect_report_signals(self.db)

    async def generate_report(
        self,
        *,
        title: str,
        report_type: str,
        signals: Dict[str, Any],
        include_opportunities: bool,
        include_recommendations: bool,
    ) -> Dict[str, Any]:
        return await generate_executive_report_with_gemini(
            title=title,
            report_type=report_type,
            signals=signals,
            include_opportunities=include_opportunities,
            include_recommendations=include_recommendations,
        )

    async def generate_recommendations(self) -> Dict[str, Any]:
        # Placeholder for future langgraph split; recommendations are already generated in generate_report.
        return {'status': 'generated_in_generate_report'}

