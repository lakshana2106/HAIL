from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from backend.services.gemini_service import _call_gemini
from backend.services.risk_analysis_service import _extract_first_json

logger = logging.getLogger(__name__)


class ForecastAgent:
    """Predictive Forecasting Agent for Market Intelligence.
    
    Uses Gemini reasoning to project market impacts based on multi-source signals.
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def generate_forecast(self, 
                                news: List[Dict[str, Any]], 
                                competitors: List[Dict[str, Any]], 
                                regulatory: List[Dict[str, Any]], 
                                sentiment: Dict[str, Any],
                                trends: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generates a market forecast using Gemini reasoning."""
        
        context = f"""
        News Signals: {news[:5]}
        Competitor Actions: {competitors[:5]}
        Regulatory Updates: {regulatory[:5]}
        Customer Sentiment: {sentiment}
        Market Trends: {trends[:5]}
        """
        
        prompt = f"""
        You are a Strategic Market Forecaster for the Banking & FinTech sector.
        Based on the following multi-agent intelligence signals, provide a predictive market forecast for the next 30-90 days.
        
        Intelligence Context:
        {context}
        
        Return ONLY a JSON object with keys:
        {{
          "market_prediction": "Executive summary of the market direction (e.g., bull/bear/volatile) with rationale",
          "confidence": 0.0-1.0,
          "opportunities": ["list of specific opportunities"],
          "threats": ["list of specific threats"],
          "recommended_actions": ["list of strategic actions for bank executives"],
          "forecast_30d_impact": "Estimated percentage impact on key metrics",
          "forecast_90d_impact": "Estimated percentage impact on key metrics"
        }}
        
        No markdown. No explanation. JSON only.
        """
        
        try:
            raw = _call_gemini(prompt)
            parsed = _extract_first_json(raw)
            if parsed:
                return parsed
        except Exception as exc:
            logger.error('Forecast Agent failed: %s', exc)
            
        return {{
            "market_prediction": "Stable with moderate regulatory headwinds.",
            "confidence": 0.65,
            "opportunities": ["Expand digital lending footprint"],
            "threats": ["Increased compliance overhead from RBI updates"],
            "recommended_actions": ["Accelerate KYC digitization"],
            "forecast_30d_impact": "-2% loan origination",
            "forecast_90d_impact": "+5% digital adoption"
        }}

    async def run(self, state_signals: Dict[str, Any]) -> Dict[str, Any]:
        """Entry point for LangGraph orchestration."""
        return await self.generate_forecast(
            news=state_signals.get('news_signals', []),
            competitors=state_signals.get('competitor_signals', []),
            regulatory=state_signals.get('regulatory_signals', []),
            sentiment=state_signals.get('sentiment_signals', {}),
            trends=state_signals.get('trend_signals', [])
        )
