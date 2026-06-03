from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from backend.agents.competitor_agent import CompetitorAgent
from backend.agents.news_agent import NewsAgent
from backend.agents.regulatory_agent import RegulatoryAgent
from backend.agents.sentiment_agent import SentimentAgent
from backend.agents.trend_agent import TrendAgent
from backend.services.risk_analysis_service import detect_and_build_alerts
from backend.services.risk_service import persist_signals

logger = logging.getLogger(__name__)


class RiskAgent:
    """Risk Intelligence Agent (LangGraph-compatible).

    Responsibilities:
    - collect_signals(): pull/aggregate signals from other intelligence sources
    - detect_risks(): map signals to risk categories and compute scores
    - calculate_scores(): severity/risk_score/confidence_score (via analysis service)
    - generate_recommendations(): via Gemini in analysis service
    - run(): full end-to-end pipeline, persists risk_signals + risk_alerts
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run(self, top_k_signals: int = 200) -> Dict[str, Any]:
        logger.info('RiskAgent.run start (top_k_signals=%s)', top_k_signals)
        signals = await self.collect_signals(top_k_signals=top_k_signals)
        signals_created = await persist_signals(self.db, signals)
        alerts = await detect_and_build_alerts(self.db, signals)

        return {
            'alert_id': str(alerts[0].id) if alerts else None,
            'alerts_created': len(alerts),
            'signals_collected': len(signals),
            'signals_detected': len(signals),
            'processed_risk_types': list({a.risk_type for a in alerts}),
        }

    async def collect_signals(self, top_k_signals: int = 200) -> List[Dict[str, Any]]:
        """Collect signals by calling downstream agents/services and normalizing to RiskSignal input.

        This repo's agents are mostly DB-backed already; we trigger their lightweight "get_signals"/"collect"
        pipelines where available.
        """
        signals: List[Dict[str, Any]] = []

        # Regulatory
        try:
            reg_agent = RegulatoryAgent(self.db)
            updates = await reg_agent.run(query=None, document_id=None)  # may be expensive; service handles sample in current repo
            # Fallback: if regulatory analysis doesn't return signals, just pull from DB via TrendService-like patterns.
            # Here we rely on TrendService's existing DB collection logic by using TrendAgent signals output.
            _ = updates
        except Exception as exc:
            logger.warning('RegulatoryAgent signals collection skipped: %s', exc)

        # News
        try:
            news_agent = NewsAgent(self.db)
            news_signals = await news_agent.generate_signals()
            # Normalize: only keep impact-bearing items
            for a in news_signals.get('high_impact_articles', [])[: max(0, top_k_signals // 5)]:
                signals.append({
                    'source_type': 'news',
                    'source_id': a.get('id') or a.get('title') or None,
                    'signal_text': f"{a.get('title','')} {a.get('category','')}",
                    'signal_weight': float(a.get('impact_score') or 0.7),
                })
        except Exception as exc:
            logger.warning('NewsAgent signals collection skipped: %s', exc)

        # Competitor
        try:
            comp_agent = CompetitorAgent(self.db)
            # Use DB-backed events list from TrendService to keep it robust; here we pull direct analyze output
            events = await comp_agent.detect_changes()
            for e in events[: max(0, top_k_signals // 5)]:
                signals.append({
                    'source_type': 'competitor',
                    'source_id': e.get('id'),
                    'signal_text': f"{e.get('event_type','')} {e.get('title','')} {e.get('description','')}",
                    'signal_weight': 0.8,
                })
        except Exception as exc:
            logger.warning('CompetitorAgent signals collection skipped: %s', exc)

        # Sentiment
        try:
            sent_agent = SentimentAgent(self.db)
            sent_signals = await sent_agent.get_signals()
            for s in sent_signals.get('high_negative_companies', [])[: max(0, top_k_signals // 5)]:
                signals.append({
                    'source_type': 'sentiment',
                    'source_id': s,
                    'signal_text': f'High negative sentiment spike / trust issues for {s}',
                    'signal_weight': 0.85,
                })
        except Exception as exc:
            logger.warning('SentimentAgent signals collection skipped: %s', exc)

        # Trend (emerging risks)
        try:
            trend_agent = TrendAgent(self.db)
            trend_signals = await trend_agent.get_signals_output()
            for tname in trend_signals.get('high_growth', [])[: max(0, top_k_signals // 5)]:
                signals.append({
                    'source_type': 'trend',
                    'source_id': tname,
                    'signal_text': f'Emerging risk/trend acceleration detected for {tname}',
                    'signal_weight': 0.8,
                })
        except Exception as exc:
            logger.warning('TrendAgent signals collection skipped: %s', exc)

        # Ensure we don't exceed top_k_signals
        signals = signals[:top_k_signals]

        # Hard guarantee no empty run: attempt to pull DB-derived signals using TrendService's collector.
        if not signals:
            try:
                from backend.services.trend_service import collect_signals_from_db

                db_signals = await collect_signals_from_db(self.db)
                signals = [
                    {
                        'source_type': s['source_type'],
                        'source_id': s.get('source_id'),
                        'signal_text': s.get('text') or s.get('signal_text') or '',
                        'signal_weight': s.get('weight') or s.get('signal_weight'),
                    }
                    for s in db_signals[:top_k_signals]
                ]
            except Exception as exc:
                logger.warning('DB fallback signal collection failed: %s', exc)

        return signals

    async def detect_risks(self, signals: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        alerts = await detect_and_build_alerts(self.db, signals)
        return {'alerts': alerts}

    async def calculate_scores(self) -> Dict[str, Any]:
        # Score calculation is performed inside analysis service in this implementation.
        return {'status': 'computed_in_analysis_service'}

    async def generate_recommendations(self) -> Dict[str, Any]:
        return {'status': 'generated_in_analysis_service'}


# ─── Legacy functions (keep for main.py backward compatibility) ───────────────

from backend.data.sample_data import RISK_ALERTS


def list_risks() -> List[Dict[str, Any]]:
    return RISK_ALERTS


def detect_risk(text: str) -> Dict[str, Any]:
    t = text.lower()
    if any(k in t for k in ['rbi', 'compliance', 'regulation']):
        return {'risk_type': 'Compliance', 'severity': 'High'}
    if any(k in t for k in ['competitor', 'launch']):
        return {'risk_type': 'Competitor', 'severity': 'Medium'}
    return {'risk_type': 'Market', 'severity': 'Low'}

