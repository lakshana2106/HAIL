from __future__ import annotations

import json
import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.risk_alert import RiskAlert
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


SEVERITY_MAP = {
    'Low': ('Low', 25),
    'Medium': ('Medium', 55),
    'High': ('High', 80),
    'Critical': ('Critical', 95),
}


def _confidence_from_signals(signals: Sequence[Dict[str, Any]]) -> float:
    # confidence 0..1 based on weighted agreement + number of sources
    if not signals:
        return 0.0
    weights = [float(s.get('signal_weight') or 0.0) for s in signals]
    avg_w = sum(weights) / len(weights)
    distinct_sources = len({s.get('source_type') for s in signals if s.get('source_type')})
    src_bonus = min(distinct_sources / 5.0, 1.0)
    conf = 0.4 * min(avg_w / 1.0, 1.0) + 0.6 * src_bonus
    return round(min(conf, 1.0), 4)


def _severity_and_score_from_confidence(confidence: float) -> Tuple[str, int]:
    # confidence 0..1 -> severity
    if confidence >= 0.85:
        return 'Critical', 95
    if confidence >= 0.70:
        return 'High', 80
    if confidence >= 0.45:
        return 'Medium', 55
    return 'Low', 25


RISK_CATEGORIES = [
    'Compliance Risk',
    'Market Risk',
    'Competitive Risk',
    'Customer Risk',
    'Fraud Risk',
    'Operational Risk',
    'Reputation Risk',
]


def _detect_risk_types(signals: Sequence[Dict[str, Any]]) -> List[str]:
    text = ' '.join([s.get('signal_text', '') for s in signals]).lower()

    hits: List[str] = []

    if any(k in text for k in ['aml', 'kyc', 'rbi', 'compliance', 'circular', 'regulation', 'sanction', 'violation']):
        hits.append('Compliance Risk')
    if any(k in text for k in ['market', 'liquidity', 'volatility', 'rate', 'inflation', 'decline']):
        hits.append('Market Risk')
    if any(k in text for k in ['competitor', 'pricing', 'launch', 'expansion', 'product', 'aggressive']):
        hits.append('Competitive Risk')
    if any(k in text for k in ['customer', 'complaint', 'review', 'downgrade', 'trust', 'negative']):
        hits.append('Customer Risk')
    if any(k in text for k in ['fraud', 'phishing', 'breach', 'breach', 'cyber', 'scam', 'security incident']):
        hits.append('Fraud Risk')
    if any(k in text for k in ['outage', 'system', 'operational', 'bug', 'incident', 'service disruption']):
        hits.append('Operational Risk')
    if any(k in text for k in ['reputation', 'scandal', 'blacklist', 'regulator outrage', 'public backlash']):
        hits.append('Reputation Risk')

    # fallback: always output at least one category
    return hits[:3] if hits else ['Market Risk']


async def analyze_risk_with_gemini(
    risk_type: str,
    signals: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    sample = '\n'.join([
        f"- [{s.get('source_type')}/{s.get('source_id')}] {str(s.get('signal_text'))[:220]}"
        for s in signals[:12]
    ])

    prompt = f"""
You are an AI Risk Intelligence analyst for the Banking & FinTech market.

Risk Type: {risk_type}

Supporting Signals (banking/fintech intelligence):
{sample}

Return ONLY a JSON object with keys:
{{
  "risk_type": "{risk_type}",
  "summary": "...",
  "impact_assessment": "...",
  "affected_areas": ["..."],
  "recommendations": ["..."],
  "priority": "Low|Medium|High|Critical"
}}

No markdown. No explanation. JSON only.
"""

    try:
        raw = _call_gemini(prompt)
        parsed = _extract_first_json(raw)
        if parsed:
            return parsed
    except Exception as exc:
        logger.warning('Gemini risk analysis failed: %s', exc)

    # Heuristic fallback
    affected = ['Compliance', 'Operations', 'Customer Experience']
    recs = [
        'Perform immediate root-cause analysis and risk mapping to impacted systems/workflows',
        'Escalate to compliance/risk committee with mitigation plan and target dates',
        'Enhance monitoring/controls and communicate transparently with stakeholders',
    ]

    return {
        'risk_type': risk_type,
        'summary': f'{risk_type} indicators detected across recent banking & fintech signals.',
        'impact_assessment': 'Potential impacts include regulatory scrutiny, financial loss, customer churn, and operational disruption depending on the category.',
        'affected_areas': affected,
        'recommendations': recs,
        'priority': 'High',
    }


async def detect_and_build_alerts(
    db: AsyncSession,
    signals: Sequence[Dict[str, Any]],
    top_risk_types: Optional[int] = 3,
) -> List[RiskAlert]:
    if not signals:
        return []

    detected_types = _detect_risk_types(signals)
    if top_risk_types:
        detected_types = detected_types[:top_risk_types]

    # Group signals by category heuristics via presence in text
    full_text = ' '.join([s.get('signal_text', '') for s in signals]).lower()

    alerts: List[RiskAlert] = []

    for risk_type in detected_types:
        # select a subset of signals relevant to the category
        cat_keywords = {
            'Compliance Risk': ['aml', 'kyc', 'compliance', 'rbi', 'regulation', 'circular'],
            'Market Risk': ['market', 'liquidity', 'volatility', 'rate', 'decline'],
            'Competitive Risk': ['competitor', 'pricing', 'launch', 'expansion', 'product'],
            'Customer Risk': ['complaint', 'review', 'negative', 'trust', 'customer'],
            'Fraud Risk': ['fraud', 'phishing', 'breach', 'cyber', 'security'],
            'Operational Risk': ['outage', 'incident', 'operational', 'system', 'disruption'],
            'Reputation Risk': ['reputation', 'scandal', 'public backlash', 'blacklist'],
        }
        kws = cat_keywords.get(risk_type, [])
        selected = [s for s in signals if any(k in s.get('signal_text', '').lower() for k in kws)]
        if not selected:
            selected = list(signals)[:10]

        confidence = _confidence_from_signals(selected)
        severity, score = _severity_and_score_from_confidence(confidence)

        gemini_payload = await analyze_risk_with_gemini(risk_type, selected)

        # map Gemini priority to severity/score
        priority = (gemini_payload.get('priority') or '').strip().title()
        if priority in SEVERITY_MAP:
            severity, score = SEVERITY_MAP[priority]

        title = (gemini_payload.get('summary') or risk_type)[:512]
        description = gemini_payload.get('impact_assessment')
        recommendations = gemini_payload.get('recommendations')
        affected_areas = gemini_payload.get('affected_areas')

        recommendations_json = recommendations or []
        impact_assessment = description or ''

        alert = RiskAlert(
            risk_type=risk_type,
            severity=severity,
            risk_score=int(score),
            title=title if title else risk_type,
            description=description[:20000] if isinstance(description, str) else None,
            impact_assessment=impact_assessment,
            recommendations=recommendations_json,
            status='open',
            confidence_score=confidence,
            created_at=datetime.utcnow(),
        )
        db.add(alert)
        await db.flush()
        alerts.append(alert)

    await db.commit()
    return alerts

