from __future__ import annotations

import json
import logging
import re
from collections import Counter
from typing import Any, Dict, List

from backend.services.gemini_service import _call_gemini

logger = logging.getLogger(__name__)

_JSON_FENCE_RE = re.compile(r'```(?:json)?\s*([\s\S]+?)\s*```')
_JSON_BRACE_RE = re.compile(r'\{[\s\S]+\}')

_SCHEMA_DEFAULTS: Dict[str, Any] = {
    'company_name': '',
    'overall_sentiment': 'neutral',
    'positive_themes': [],
    'negative_themes': [],
    'emerging_issues': [],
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


def _heuristic_insight(
    company_name: str,
    stats: Dict[str, Any],
    topic_freq: List[Dict[str, Any]],
    sample_reviews: List[str],
) -> Dict[str, Any]:
    """Rule-based fallback when Gemini is unavailable."""
    dist = stats.get('distribution', {})
    pos = dist.get('positive', 0)
    neg = dist.get('negative', 0)
    neu = dist.get('neutral', 0)
    total = pos + neg + neu or 1
    if pos / total > 0.6:
        overall = 'positive'
    elif neg / total > 0.4:
        overall = 'negative'
    else:
        overall = 'neutral'

    top_topics = [t['topic'] for t in topic_freq[:5]]
    return {
        'company_name': company_name,
        'overall_sentiment': overall,
        'positive_themes': top_topics[:3],
        'negative_themes': top_topics[3:5],
        'emerging_issues': [],
        'recommendations': [
            f'Address top complaints in {top_topics[0]}' if top_topics else 'Collect more reviews',
        ],
    }


def generate_insight(
    company_name: str,
    stats: Dict[str, Any],
    topic_freq: List[Dict[str, Any]],
    sample_reviews: List[str],
) -> Dict[str, Any]:
    fallback = {**_SCHEMA_DEFAULTS, 'company_name': company_name}

    dist = stats.get('distribution', {})
    pct = stats.get('sentiment_pct', {})
    topics_str = ', '.join(f"{t['topic']} ({t['count']}x)" for t in topic_freq[:10])
    samples_str = '\n'.join(f'- {r[:200]}' for r in sample_reviews[:8])

    prompt = f"""You are a senior customer experience analyst for an Indian bank.

Company: {company_name}
Total Reviews: {stats.get('total', 0)} | Analyzed: {stats.get('analyzed', 0)}
Sentiment: positive={pct.get('positive', 0)}% neutral={pct.get('neutral', 0)}% negative={pct.get('negative', 0)}%
Avg Rating: {stats.get('avg_rating', 'N/A')}
Top Topics: {topics_str or 'N/A'}

Sample Reviews:
{samples_str or 'No reviews available'}

Return ONLY a JSON object with exactly these keys:
- company_name (string)
- overall_sentiment (string: "positive" | "neutral" | "negative")
- positive_themes (array of strings — top 5 things customers praise)
- negative_themes (array of strings — top 5 recurring complaints)
- emerging_issues (array of strings — new or escalating problems detected)
- recommendations (array of strings — 3-5 actionable improvements)

No markdown. No explanation. JSON only."""

    try:
        raw = _call_gemini(prompt)
        parsed = _extract_json(raw)
        if parsed:
            for k, v in _SCHEMA_DEFAULTS.items():
                if k not in parsed:
                    parsed[k] = v
            parsed['company_name'] = company_name
            return parsed
        fallback['positive_themes'] = [raw[:300]]
        return fallback
    except Exception as exc:
        logger.warning('Gemini insight generation failed for %s: %s', company_name, exc)
        return _heuristic_insight(company_name, stats, topic_freq, sample_reviews)
