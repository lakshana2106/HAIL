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


def calculate_weighted_risk_score(signals: Sequence[Dict[str, Any]]) -> int:
    """Calculates a deterministic risk score based on source weights:
    40% Regulatory, 20% Sentiment, 20% Competitor, 20% Market.
    """
    if not signals:
        return 0
    
    weights = {
        'regulatory': 0.4,
        'sentiment': 0.2,
        'competitor': 0.2,
        'news': 0.1,  # mapping 'news' as part of market/news context
        'trend': 0.1,
    }
    
    source_scores: Dict[str, List[float]] = {}
    for s in signals:
        st = s.get('source_type', 'market').lower()
        if st not in source_scores:
            source_scores[st] = []
        source_scores[st].append(float(s.get('signal_weight') or 0.5))
        
    final_score = 0.0
    for src, weight in weights.items():
        if src in source_scores:
            avg_src_score = sum(source_scores[src]) / len(source_scores[src])
            final_score += avg_src_score * weight * 100
        else:
            # If a source is missing, we redistribute or just keep it at 0
            pass
            
    # Normalize if some sources are missing to keep scale 0-100 relative to available signals
    present_weight = sum(w for src, w in weights.items() if src in source_scores)
    if present_weight > 0:
        final_score = (final_score / (present_weight * 100)) * 100
        
    return int(min(max(final_score, 0), 100))


def get_severity_from_score(score: int) -> str:
    if score >= 85: return 'Critical'
    if score >= 70: return 'High'
    if score >= 40: return 'Medium'
    return 'Low'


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

    alerts: List[RiskAlert] = []

    # Calculate global weighted score for the dashboard
    global_score = calculate_weighted_risk_score(signals)

    for risk_type in detected_types:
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

        # Use weighted score for the specific category as well
        score = calculate_weighted_risk_score(selected)
        severity = get_severity_from_score(score)

        gemini_payload = await analyze_risk_with_gemini(risk_type, selected)

        title = (gemini_payload.get('summary') or risk_type)[:512]
        description = gemini_payload.get('impact_assessment')
        recommendations = gemini_payload.get('recommendations')
        
        # Merge manual weights with Gemini priorities if they differ significantly
        g_priority = (gemini_payload.get('priority') or '').strip().title()
        if g_priority == 'Critical' and severity != 'Critical':
            severity = 'Critical'
            score = max(score, 90)

        alert = RiskAlert(
            risk_type=risk_type,
            severity=severity,
            risk_score=int(score),
            title=title if title else risk_type,
            description=description[:20000] if isinstance(description, str) else None,
            impact_assessment=description or '',
            recommendations=recommendations or [],
            status='open',
            confidence_score=_confidence_from_signals(selected),
            created_at=datetime.utcnow(),
        )
        db.add(alert)
        await db.flush()
        alerts.append(alert)

    await db.commit()
    return alerts

