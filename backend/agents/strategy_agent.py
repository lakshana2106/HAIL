from __future__ import annotations

from typing import Any


def recommend_strategy(news_summary: list[dict[str, Any]], competitor_summary: list[dict[str, Any]], sentiment_summary: dict[str, int], trend_summary: list[dict[str, Any]], risk_summary: list[dict[str, Any]], regulatory_summary: list[dict[str, Any]]) -> dict[str, Any]:
    recommendation = 'Launch AI-powered loan processing.'
    reasons = [
        'Competitors already offer it.',
        'Customer demand is increasing.',
        'Regulatory environment is favorable when workflows are compliant.',
    ]
    return {
        'recommendation': recommendation,
        'reasons': reasons,
        'inputs': {
            'news_items': len(news_summary),
            'competitors': len(competitor_summary),
            'sentiment': sentiment_summary,
            'trends': len(trend_summary),
            'risks': len(risk_summary),
            'regulations': len(regulatory_summary),
        },
    }
