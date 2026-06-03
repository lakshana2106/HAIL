from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from backend.services.executive_report_service import collect_report_signals
from backend.services.report_generation_service import generate_executive_report_with_gemini

from backend.models.recommendation import AgentRecommendation

logger = logging.getLogger(__name__)


class ExecutiveReportAgent:
    """Executive Report Agent (LangGraph-compatible)."""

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
        
        # AI 2.0 Feature: Human-in-the-Loop
        # Automatically propose a top-level recommendation for approval based on the summary
        if report_payload.get('executive_summary'):
            summary = report_payload.get('executive_summary')
            rec_text = f"Based on the latest analysis: {summary[:250]}... Propose a comprehensive risk mitigation strategy."
            rec = AgentRecommendation(
                agent_source='Executive Agent',
                recommendation_text=rec_text,
                status='pending'
            )
            self.db.add(rec)
            await self.db.commit()
            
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

