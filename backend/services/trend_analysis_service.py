from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List

from backend.services.gemini_service import _call_gemini

logger = logging.getLogger(__name__)

_JSON_FENCE_RE = re.compile(r'```(?:json)?\s*([\s\S]+?)\s*```')
_JSON_BRACE_RE = re.compile(r'\{[\s\S]+\}')

_SCHEMA_DEFAULTS: Dict[str, Any] = {
    'trend_name': '',
    'summary': '',
    'market_impact': '',
    'opportunities': [],
    'risks': [],
    'recommendations': [],
}


def _extract_json(text: str) -> Dict[str, Any]:
    m = _JSON_FENCE_RE.search(text)
    if m:
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass
    m2 = _JSON_BRACE_RE.search(text)
    if m2:
        try:
            return json.loads(m2.group(0))
        except json.JSONDecodeError:
            pass
    return {}


def _heuristic_analysis(
    trend_name: str,
    trend_category: str,
    trend_score: float,
    growth_rate: float,
    sample_signals: List[str],
) -> Dict[str, Any]:
    strength = 'strong' if trend_score > 0.7 else ('moderate' if trend_score > 0.4 else 'emerging')
    return {
        'trend_name': trend_name,
        'summary': (
            f'{trend_name} is showing {strength} momentum in the Indian banking and fintech market, '
            f'with a trend score of {trend_score:.2f} and {growth_rate:.1f}% estimated growth rate. '
            f'Category: {trend_category}.'
        ),
        'market_impact': (
            f'Broad market adoption expected. Key players are accelerating {trend_name.lower()} initiatives.'
        ),
        'opportunities': [
            f'Early investment in {trend_name} infrastructure',
            f'Partnership with {trend_category.lower()} vendors',
            f'Develop {trend_name.lower()} product features for retail customers',
        ],
        'risks': [
            f'Rapid pace of change may outpace internal capability',
            f'Regulatory uncertainty around {trend_name.lower()}',
        ],
        'recommendations': [
            f'Establish a dedicated {trend_name} task force',
            f'Pilot {trend_name.lower()} features in next product sprint',
            f'Monitor competitor adoption and adjust roadmap quarterly',
        ],
    }


def analyze_trend(
    trend_name: str,
    trend_category: str,
    trend_score: float,
    growth_rate: float,
    confidence_score: float,
    sample_signals: List[str],
) -> Dict[str, Any]:
    fallback = {**_SCHEMA_DEFAULTS, 'trend_name': trend_name}
    signals_str = '\n'.join(f'- {s[:200]}' for s in sample_signals[:8])

    prompt = f"""You are a senior banking & fintech market intelligence strategist in India.

Trend: {trend_name}
Category: {trend_category}
Trend Score: {trend_score:.2f} / 1.0
Growth Rate: {growth_rate:.1f}%
Confidence: {confidence_score:.2f} / 1.0

Supporting signals:
{signals_str or '(no signals yet — use domain knowledge)'}

Return ONLY a JSON object with exactly these keys:
- trend_name (string)
- summary (string, 2-3 sentences, executive-ready)
- market_impact (string, 1-2 sentences on market-wide effect)
- opportunities (array of 3-5 strings — actionable opportunities for an Indian bank)
- risks (array of 2-4 strings — risks if this trend is ignored or mishandled)
- recommendations (array of 3-5 strings — specific next steps)

No markdown. No explanation. JSON only."""

    try:
        raw = _call_gemini(prompt)
        parsed = _extract_json(raw)
        if parsed:
            for k, v in _SCHEMA_DEFAULTS.items():
                if k not in parsed:
                    parsed[k] = v
            parsed['trend_name'] = trend_name
            return parsed
        fallback['summary'] = raw[:600]
        return fallback
    except Exception as exc:
        logger.warning('Gemini trend analysis failed for %s: %s', trend_name, exc)
        return _heuristic_analysis(trend_name, trend_category, trend_score, growth_rate, sample_signals)
