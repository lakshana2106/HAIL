from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List

from backend.services.gemini_service import _call_gemini

logger = logging.getLogger(__name__)

_JSON_FENCE_RE = re.compile(r'```(?:json)?\s*([\s\S]+?)\s*```')
_JSON_BRACE_RE = re.compile(r'\{[\s\S]+\}')


def _extract_json(text: str) -> Dict[str, Any]:
    # Try fenced code block first
    m = _JSON_FENCE_RE.search(text)
    if m:
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass
    # Try bare JSON object
    m2 = _JSON_BRACE_RE.search(text)
    if m2:
        try:
            return json.loads(m2.group(0))
        except json.JSONDecodeError:
            pass
    return {}


_ANALYSIS_SCHEMA = {
    'competitor': '',
    'market_position': '',
    'feature_gaps': [],
    'pricing_insights': [],
    'opportunities': [],
    'threats': [],
    'recommendations': [],
}


def generate_competitor_analysis(
    competitor_name: str,
    products: List[Dict[str, Any]],
    recent_events: List[Dict[str, Any]],
) -> Dict[str, Any]:
    prompt = f"""You are a senior market intelligence analyst for an Indian bank.

Competitor: {competitor_name}
Products (up to 5):
{json.dumps(products[:5], default=str, indent=2)}
Recent activity:
{json.dumps(recent_events[:10], default=str, indent=2)}

Return ONLY a JSON object with exactly these keys:
- competitor (string)
- market_position (string, 2-3 sentences)
- feature_gaps (array of strings — gaps vs a leading bank)
- pricing_insights (array of strings)
- opportunities (array of strings — for our bank)
- threats (array of strings — threats to our bank)
- recommendations (array of strings — actionable)

No markdown, no explanation. JSON only."""

    fallback: Dict[str, Any] = {**_ANALYSIS_SCHEMA, 'competitor': competitor_name}

    try:
        raw = _call_gemini(prompt)
        parsed = _extract_json(raw)
        if parsed:
            # Ensure all required keys exist
            for k, default in _ANALYSIS_SCHEMA.items():
                if k not in parsed:
                    parsed[k] = default
            return parsed
        # Gemini returned text but no valid JSON — use as market_position
        fallback['market_position'] = raw[:800]
        return fallback
    except Exception as exc:
        logger.warning('Gemini analysis failed for %s: %s', competitor_name, exc)
        return fallback
