from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.database import get_db
from backend.models.workflow_run import WorkflowRun

logger = logging.getLogger(__name__)

router = APIRouter(tags=['workflows'])


@router.get('/workflows', response_model=Dict[str, Any])
async def list_workflows(limit: int = 20, offset: int = 0, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    q = select(WorkflowRun).order_by(WorkflowRun.started_at.desc()).limit(limit).offset(offset)
    rows = (await db.execute(q)).scalars().all()
    return {
        'data': [
            {
                'id': str(w.id),
                'started_at': w.started_at,
                'completed_at': w.completed_at,
                'status': w.status,
                'execution_log': w.execution_log,
                'generated_report_id': str(w.generated_report_id) if w.generated_report_id else None,
            }
            for w in rows
        ],
        'meta': {'total': len(rows), 'limit': limit, 'offset': offset},
    }


@router.get('/workflows/latest', response_model=Dict[str, Any])
async def latest_workflow(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    q = select(WorkflowRun).order_by(WorkflowRun.started_at.desc()).limit(1)
    row = (await db.execute(q)).scalars().first()
    if not row:
        raise HTTPException(status_code=404, detail='No workflow runs found')

    return {
        'data': {
            'id': str(row.id),
            'started_at': row.started_at,
            'completed_at': row.completed_at,
            'status': row.status,
            'execution_log': row.execution_log,
            'generated_report_id': str(row.generated_report_id) if row.generated_report_id else None,
        }
    }


@router.get('/workflows/{id}', response_model=Dict[str, Any])
async def workflow_detail(id: str, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    row = (await db.execute(select(WorkflowRun).where(WorkflowRun.id == id))).scalars().first()
    if not row:
        raise HTTPException(status_code=404, detail='Workflow run not found')

    # dashboard-ready projections
    timeline = [
        {
            'node': e.get('node'),
            'status': e.get('status'),
            'error': e.get('error'),
            'duration_ms': e.get('duration_ms'),
        }
        for e in (row.execution_log or [])
    ]

    return {
        'data': {
            'id': str(row.id),
            'started_at': row.started_at,
            'completed_at': row.completed_at,
            'status': row.status,
            'execution_log': row.execution_log,
            'generated_report_id': str(row.generated_report_id) if row.generated_report_id else None,
        },
        'dashboard': {
            'workflow_status': row.status,
            'agent_execution_timeline': timeline,
            'success_failure_metrics': {
                'success_count': sum(1 for e in timeline if e.get('status') == 'success'),
                'failure_count': sum(1 for e in timeline if e.get('status') == 'failed'),
            },
            'last_generated_report_id': str(row.generated_report_id) if row.generated_report_id else None,
        },
    }


@router.post('/workflows/run', response_model=Dict[str, Any])
async def run_workflow(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    # Actual workflow execution is in MarketIntelligenceGraph.
    # Here we keep API thin to avoid duplicating orchestration.
    from backend.orchestrator.market_intelligence_graph import MarketIntelligenceGraph

    from datetime import datetime
    import uuid

    run = WorkflowRun(status='running', started_at=datetime.utcnow(), execution_log=[])
    db.add(run)
    await db.flush()

    graph = MarketIntelligenceGraph(db)
    result = await graph.run()

    state = result.get('state') or {}
    execution_log = state.get('execution_log') or result.get('execution_log') or []
    status = result.get('status')

    run.execution_log = execution_log
    run.completed_at = datetime.utcnow()
    run.status = 'completed' if status == 'completed' else 'failed'

    # Best-effort: report id may be stored by ExecutiveReportAgent signals.
    # Current implementation stores report payload only; DB create stores reports separately.
    await db.commit()

    return {
        'id': str(run.id),
        'status': run.status,
        'execution_log': run.execution_log,
        'state': state,
    }

