from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy import Float, Integer, String, Text, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.risk_alert import RiskAlert
from backend.models.risk_signal import RiskSignal

logger = logging.getLogger(__name__)


SEVERITY_ORDER = {
    'Low': 1,
    'Medium': 2,
    'High': 3,
    'Critical': 4,
}


def _severity_bucket(severity: str) -> str:
    # normalize
    normalized = (severity or '').strip().title()
    return normalized if normalized in SEVERITY_ORDER else 'Low'


async def persist_signals(db: AsyncSession, signals: Sequence[Dict[str, Any]]) -> int:
    if not signals:
        return 0
    rows = [
        RiskSignal(
            source_type=s['source_type'],
            source_id=s.get('source_id'),
            signal_text=s['signal_text'],
            signal_weight=s.get('signal_weight'),
        )
        for s in signals
    ]
    db.add_all(rows)
    await db.flush()
    return len(rows)


async def list_risk_alerts(
    db: AsyncSession,
    limit: int = 20,
    offset: int = 0,
    high_only: bool = False,
) -> List[RiskAlert]:
    q = select(RiskAlert).order_by(RiskAlert.created_at.desc())
    if high_only:
        q = q.where(RiskAlert.severity.in_(['High', 'Critical']))
    q = q.limit(limit).offset(offset)
    res = await db.execute(q)
    return list(res.scalars().all())


async def get_risk_alert(db: AsyncSession, alert_id: str) -> Optional[RiskAlert]:
    res = await db.execute(select(RiskAlert).where(RiskAlert.id == alert_id))
    return res.scalar_one_or_none()


async def list_recent_signals(
    db: AsyncSession,
    limit: int = 20,
) -> List[RiskSignal]:
    res = await db.execute(
        select(RiskSignal).order_by(RiskSignal.created_at.desc()).limit(limit)
    )
    return list(res.scalars().all())


async def dashboard_heatmap(db: AsyncSession, limit_categories: int = 50) -> List[Dict[str, Any]]:
    """Return frontend-ready heatmap data.

    Shape: [{ risk_category, severity, count, avg_risk_score }]
    """
    q = (
        select(
            RiskAlert.risk_type.label('risk_category'),
            RiskAlert.severity.label('severity'),
            func.count(RiskAlert.id).label('count'),
            func.avg(RiskAlert.risk_score).label('avg_risk_score'),
        )
        .group_by(RiskAlert.risk_type, RiskAlert.severity)
        .order_by(func.count(RiskAlert.id).desc())
        .limit(limit_categories)
    )
    rows = (await db.execute(q)).all()
    out: List[Dict[str, Any]] = []
    for r in rows:
        out.append(
            {
                'risk_category': r.risk_category,
                'severity': _severity_bucket(r.severity),
                'count': int(r.count),
                'avg_risk_score': float(r.avg_risk_score or 0.0),
            }
        )
    return out


async def dashboard_leaderboard(db: AsyncSession, limit: int = 12) -> List[Dict[str, Any]]:
    q = (
        select(
            RiskAlert.risk_type,
            RiskAlert.severity,
            RiskAlert.risk_score,
            RiskAlert.confidence_score,
            RiskAlert.title,
            RiskAlert.created_at,
        )
        .order_by(RiskAlert.severity, RiskAlert.risk_score.desc(), RiskAlert.created_at.desc())
        .limit(limit)
    )
    rows = (await db.execute(q)).all()

    # python-side rank by severity then score
    items: List[Tuple[int, Dict[str, Any]]] = []
    for r in rows:
        sev = _severity_bucket(r.severity)
        rank_score = SEVERITY_ORDER.get(sev, 1) * 1000 + int(r.risk_score or 0)
        items.append(
            (
                rank_score,
                {
                    'risk_type': r.risk_type,
                    'severity': sev,
                    'risk_score': int(r.risk_score or 0),
                    'confidence_score': float(r.confidence_score or 0.0),
                    'title': r.title,
                },
            )
        )

    items.sort(key=lambda x: x[0], reverse=True)
    return [{'rank': i + 1, **item} for i, (_, item) in enumerate(items[:limit])]


async def severity_distribution(db: AsyncSession) -> Dict[str, int]:
    q = (
        select(RiskAlert.severity, func.count(RiskAlert.id))
        .group_by(RiskAlert.severity)
    )
    rows = (await db.execute(q)).all()
    dist: Dict[str, int] = {'Low': 0, 'Medium': 0, 'High': 0, 'Critical': 0}
    for sev, cnt in rows:
        dist[_severity_bucket(sev)] = int(cnt)
    return dist


async def risk_timeline(db: AsyncSession, days: int = 14) -> List[Dict[str, Any]]:
    """Simple daily timeline for last N days."""
    end = datetime.utcnow().date()
    start = end - timedelta(days=days - 1)

    # Use Postgres date trunc for created_at
    q = (
        select(
            func.date_trunc('day', RiskAlert.created_at).label('day'),
            func.count(RiskAlert.id).label('count'),
            func.avg(RiskAlert.risk_score).label('avg_risk_score'),
        )
        .where(RiskAlert.created_at >= start)
        .group_by(func.date_trunc('day', RiskAlert.created_at))
        .order_by(func.date_trunc('day', RiskAlert.created_at))
    )
    rows = (await db.execute(q)).all()

    out: List[Dict[str, Any]] = []
    for r in rows:
        day = r.day
        period = day.strftime('%Y-%m-%d') if hasattr(day, 'strftime') else str(day)
        out.append(
            {
                'period': period,
                'count': int(r.count),
                'avg_risk_score': float(r.avg_risk_score or 0.0),
            }
        )

    return out


async def critical_alerts(db: AsyncSession, limit: int = 10) -> List[RiskAlert]:
    q = (
        select(RiskAlert)
        .where(RiskAlert.severity == 'Critical')
        .order_by(RiskAlert.created_at.desc())
        .limit(limit)
    )
    rows = (await db.execute(q)).scalars().all()
    return list(rows)

