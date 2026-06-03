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
    'summary': '',
    'impact_level': 'Medium',
    'affected_entities': [],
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


def analyze_article(
    title: str,
    content: str,
    entities: List[str],
    category: str,
) -> Dict[str, Any]:
    prompt = f"""You are a senior banking & fintech market intelligence analyst.

News Article:
Title: {title}
Category: {category}
Entities involved: {', '.join(entities) or 'N/A'}
Content: {content[:1500]}

Return ONLY a JSON object with exactly these keys:
- summary (string, 2-3 sentences, executive-ready)
- impact_level (string: "High" | "Medium" | "Low")
- affected_entities (array of strings — banks, fintechs, regulators impacted)
- opportunities (array of strings — business opportunities for an Indian bank)
- risks (array of strings — risks/threats)
- recommendations (array of strings — actionable next steps)

No markdown. No explanation. JSON only."""

    fallback = {**_SCHEMA_DEFAULTS, 'summary': f'{title}. {content[:300]}'}

    try:
        raw = _call_gemini(prompt)
        parsed = _extract_json(raw)
        if parsed:
            for k, v in _SCHEMA_DEFAULTS.items():
                if k not in parsed:
                    parsed[k] = v
            return parsed
        fallback['summary'] = raw[:800]
        return fallback
    except Exception as exc:
        logger.warning('Gemini news analysis failed: %s', exc)
        return fallback
