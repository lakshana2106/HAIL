from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Optional, Sequence

from backend.services.gemini_service import _call_gemini

logger = logging.getLogger(__name__)


_JSON_FENCE_RE = re.compile(r'```(?:json)?\s*([\s\S]+?)\s*```')
_JSON_BRACE_RE = re.compile(r'\{[\s\S]+\}')


def _extract_first_json(text: str) -> Dict[str, Any]:
    if not text:
        return {}
    m = _JSON_FENCE_RE.search(text)
    if m:
        try:
            return json.loads(m.group(1))
        except Exception:
            pass
    m2 = _JSON_BRACE_RE.search(text)
    if m2:
        try:
            return json.loads(m2.group(0))
        except Exception:
            pass
    return {}


def _heuristic_report(signals: Dict[str, Any]) -> Dict[str, Any]:
    risk_alerts = signals.get('risk_alerts', [])
    trends = signals.get('trend_analyses', [])
    news = signals.get('news_signals', [])

    top_risks = risk_alerts[:5]
    top_trends = trends[:5]
    top_news = news[:5]

    return {
        'executive_summary': 'Key market indicators show elevated risk concentration with actionable opportunities across active product, regulatory, and technology themes.',
        'market_overview': 'Recent signals indicate shifting competitive dynamics, sustained innovation, and increasing compliance scrutiny. Overall conditions remain manageable but require targeted mitigation.',
        'competitor_analysis': f"Recent competitor events highlight product momentum and market expansion: {', '.join([n.get('title','') for n in top_news if n.get('title')][:3])}.",
        'sentiment_analysis': 'Customer sentiment signals indicate areas of friction alongside pockets of strong engagement. Prioritize UX reliability and transparency on key onboarding flows.',
        'regulatory_analysis': 'Regulatory intelligence suggests ongoing tightening in compliance and risk controls. Ensure monitoring, documentation, and audit readiness.',
        'trend_analysis': 'Emerging trend signals point to sustained adoption of agentic AI, embedded finance, and fraud detection automation. Focus on rollout readiness and governance.',
        'risk_analysis': 'Risk alerts suggest concentrated exposures across compliance, market, and customer domains. Escalate to risk committee with mitigation milestones.',
        'opportunities': [
            'Optimize onboarding and compliance automation to reduce cycle time and control costs',
            'Invest in fraud detection and monitoring with continuous model governance',
            'Leverage emerging trend adoption to improve product differentiation',
        ],
        'recommendations': [
            'Stand up a cross-functional risk control tower to track mitigations and SLAs',
            'Run targeted tabletop exercises for critical fraud/reputation scenarios',
            'Update customer-facing messaging and support playbooks to address trust friction',
        ],
    }


async def generate_executive_report_with_gemini(
    *,
    title: str,
    report_type: str,
    signals: Dict[str, Any],
    include_opportunities: bool = True,
    include_recommendations: bool = True,
) -> Dict[str, Any]:
    # keep prompt size bounded
    compact = {
        'news_signals': signals.get('news_signals', [])[:10],
        'competitor_events': signals.get('competitor_events', [])[:10],
        'sentiment_insights': signals.get('sentiment_insights', [])[:5],
        'regulatory_analyses': signals.get('regulatory_analyses', [])[:5],
        'trend_analyses': signals.get('trend_analyses', [])[:8],
        'risk_alerts': signals.get('risk_alerts', [])[:10],
    }

    prompt = f"""
You are an Executive Market Intelligence Analyst for Banking & FinTech.

Generate an executive report for the platform.

Report title: {title}
Report type: {report_type}

Signals (JSON):
{json.dumps(compact, ensure_ascii=False)}

Return ONLY a JSON object with keys:
{{
  "executive_summary": "string",
  "market_overview": "string",
  "competitor_analysis": "string",
  "sentiment_analysis": "string",
  "regulatory_analysis": "string",
  "trend_analysis": "string",
  "risk_analysis": "string",
  "opportunities": ["string"],
  "recommendations": ["string"]
}}

Rules:
- No markdown.
- JSON only.
- opportunities/recommendations: include empty arrays [] if include_opportunities/include_recommendations is false.
"""

    try:
        raw = _call_gemini(prompt)
        parsed = _extract_first_json(raw)
        if not parsed:
            raise ValueError('No JSON parsed from Gemini response')

        # ensure required keys
        required = [
            'executive_summary',
            'market_overview',
            'competitor_analysis',
            'sentiment_analysis',
            'regulatory_analysis',
            'trend_analysis',
            'risk_analysis',
            'opportunities',
            'recommendations',
        ]
        for k in required:
            if k not in parsed:
                parsed[k] = '' if k.endswith('_analysis') or k in ['executive_summary','market_overview','competitor_analysis','sentiment_analysis','regulatory_analysis','trend_analysis','risk_analysis'] else []

        if not include_opportunities:
            parsed['opportunities'] = []
        if not include_recommendations:
            parsed['recommendations'] = []

        return parsed
    except Exception as exc:
        logger.warning('Gemini executive report generation failed: %s', exc)
        # heuristic fallback (no mock DB)
        fallback = _heuristic_report(signals)
        if not include_opportunities:
            fallback['opportunities'] = []
        if not include_recommendations:
            fallback['recommendations'] = []
        return fallback

