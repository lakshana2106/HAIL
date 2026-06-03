from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.data.sample_data import TRENDS as SAMPLE_TRENDS
from backend.models.trend import MarketTrend, TrendSignal
from backend.services.trend_service import (
    TREND_DEFINITIONS,
    collect_signals_from_db,
    detect_trends_from_signals,
    get_opportunity_trends,
    get_signal_breakdown,
    get_top_trends,
    get_trend,
    list_trends as db_list_trends,
    persist_signals,
    upsert_trend,
    _augment_with_sample_signals,
)
from backend.services.trend_analysis_service import analyze_trend

logger = logging.getLogger(__name__)


class TrendAgent:
    """LangGraph-ready Trend Intelligence Agent."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run(self) -> Dict[str, Any]:
        """Full pipeline: collect signals → detect trends → persist."""
        signals = await self.collect_signals()
        scored = await self.detect_trends(signals)
        count = 0
        for td in scored:
            await upsert_trend(self.db, td)
            count += 1
        await self.db.commit()
        top = scored[0]['trend_name'] if scored else None
        return {
            'trends_detected': count,
            'signals_collected': len(signals),
            'top_trend': top,
        }

    async def collect_signals(self) -> List[Dict[str, Any]]:
        db_signals = await collect_signals_from_db(self.db)
        # Always augment with sample signals so scoring works before DB is populated
        sample = _augment_with_sample_signals()
        return db_signals + sample

    async def detect_trends(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return detect_trends_from_signals(signals)

    async def calculate_scores(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return detect_trends_from_signals(signals)

    async def generate_analysis(self, trend_id: str) -> Dict[str, Any]:
        trend = await get_trend(self.db, trend_id)
        if not trend:
            return {'error': 'trend not found'}

        # Fetch sample signals for context
        signals_rows = (await self.db.execute(
            select(TrendSignal).where(TrendSignal.trend_id == trend.id).limit(10)
        )).scalars().all()
        sample_texts = [s.signal_text for s in signals_rows]

        result = analyze_trend(
            trend_name=trend.trend_name,
            trend_category=trend.trend_category or 'Unknown',
            trend_score=trend.trend_score or 0.0,
            growth_rate=trend.growth_rate or 0.0,
            confidence_score=trend.confidence_score or 0.0,
            sample_signals=sample_texts,
        )
        # Persist analysis back to trend record
        await upsert_trend(self.db, {
            'trend_name': trend.trend_name,
            **result,
        })
        await self.db.commit()
        return result

    async def get_signals_output(self) -> Dict[str, Any]:
        """Downstream-ready output for Risk Agent, Executive Report Agent, LangGraph."""
        top = await get_top_trends(self.db, limit=10)
        opportunities = await get_opportunity_trends(self.db, limit=5)
        return {
            'top_trends': [
                {
                    'trend_name': t.trend_name,
                    'trend_score': t.trend_score,
                    'growth_rate': t.growth_rate,
                    'category': t.trend_category,
                }
                for t in top
            ],
            'opportunity_trends': [t.trend_name for t in opportunities],
            'high_growth': [
                t.trend_name for t in top if (t.growth_rate or 0) > 25
            ],
        }


# ─── Legacy functions (backward-compatible with main.py) ─────────────────────

def list_trends() -> List[Dict[str, Any]]:
    return SAMPLE_TRENDS


def trend_forecast(trend_name: str) -> Dict[str, Any]:
    history = [44.0, 46.0, 48.0, 50.0, 54.0, 57.0, 61.0, 66.0, 70.0]
    latest = history[-1]
    # Adjust multipliers by trend strength from TREND_DEFINITIONS
    td = next((t for t in TREND_DEFINITIONS if t['trend_name'].lower() == trend_name.lower()), None)
    multiplier = td['base_weight'] if td else 0.85
    forecast_30d = round(latest * (1 + multiplier * 0.2), 2)
    forecast_90d = round(latest * (1 + multiplier * 0.5), 2)
    return {
        'trend': trend_name,
        'forecast_30d': forecast_30d,
        'forecast_90d': forecast_90d,
        'confidence_interval': [round(forecast_30d * 0.9, 2), round(forecast_30d * 1.1, 2)],
        'history': history,
        'category': td['trend_category'] if td else 'technology',
    }
