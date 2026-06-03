from __future__ import annotations

import logging
import time
from dataclasses import asdict
from typing import Any, Dict, Optional, Callable, Awaitable

from sqlalchemy.ext.asyncio import AsyncSession

try:
    # Optional dependency; if not installed, fallback to sequential execution.
    from langgraph.graph import StateGraph, START, END  # type: ignore
except Exception:  # pragma: no cover
    StateGraph = None  # type: ignore
    START = None  # type: ignore
    END = None  # type: ignore

from backend.orchestrator.graph_state import MarketIntelligenceState

from backend.agents.news_agent import NewsAgent
from backend.agents.competitor_agent import CompetitorAgent
from backend.agents.sentiment_agent import SentimentAgent
from backend.agents.regulatory_agent import RegulatoryAgent
from backend.agents.trend_agent import TrendAgent
from backend.agents.risk_agent import RiskAgent
from backend.agents.executive_report_agent import ExecutiveReportAgent

logger = logging.getLogger(__name__)


async def _run_node(fn: Callable[[MarketIntelligenceState], Awaitable[MarketIntelligenceState]],
                    state: MarketIntelligenceState,
                    execution_log: list[dict[str, Any]],
                    node_name: str) -> MarketIntelligenceState:
    started = time.time()
    try:
        state = await fn(state)
        status = 'success'
        err: Optional[str] = None
    except Exception as exc:
        status = 'failed'
        err = str(exc)
        logger.exception('Node %s failed', node_name)
        # keep state; mark error
    finally:
        execution_log.append({
            'node': node_name,
            'status': status,
            'error': err,
            'duration_ms': int((time.time() - started) * 1000),
        })
    return state


class MarketIntelligenceGraph:
    """LangGraph-ready orchestrator.

    Workflow:
      News -> Competitor -> Sentiment -> Regulatory -> Trend -> Risk -> ExecutiveReport

    Designed so new agents can be added by inserting new node functions.
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run(self, *, report_title: str = 'Executive Market Intelligence Report', report_type: str = 'Executive') -> Dict[str, Any]:
        state = MarketIntelligenceState()
        state.execution_log = []

        async def news_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = NewsAgent(self.db)
            result = await agent.generate_signals()
            s.news_signals = result.get('high_impact_articles', [])
            s.execution_log = s.execution_log
            return s

        async def competitor_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = CompetitorAgent(self.db)
            events = await agent.detect_changes()
            s.competitor_signals = events
            return s

        async def sentiment_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = SentimentAgent(self.db)
            signals = await agent.get_signals()
            s.sentiment_signals = signals
            return s

        async def regulatory_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = RegulatoryAgent(self.db)
            # run() persists analyses; returns analysis result
            # We'll use list of recent persisted analyses indirectly via agent.run if it accepts query.
            # Current repo regulatory_agent.run expects query/document_id; pass None.
            _ = await agent.run(query=None, document_id=None)
            # pull latest via service-backed tables is handled in ExecutiveReportAgent.collect_signals
            s.regulatory_signals = [{'status': 'collected'}]
            return s

        async def trend_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = TrendAgent(self.db)
            out = await agent.get_signals_output()
            s.trend_signals = out
            return s

        async def risk_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = RiskAgent(self.db)
            res = await agent.run(top_k_signals=200)
            s.risk_signals = res
            return s

        async def executive_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = ExecutiveReportAgent(self.db)
            report_result = await agent.run(
                title=report_title,
                report_type=report_type,
                include_opportunities=True,
                include_recommendations=True,
            )
            s.report = report_result.get('report_payload')
            return s

        nodes = [
            ('news_node', news_node),
            ('competitor_node', competitor_node),
            ('sentiment_node', sentiment_node),
            ('regulatory_node', regulatory_node),
            ('trend_node', trend_node),
            ('risk_node', risk_node),
            ('executive_node', executive_node),
        ]

        if StateGraph is None:
            # Fallback sequential execution when langgraph isn't installed.
            for node_name, fn in nodes:
                state = await _run_node(fn, state, state.execution_log, node_name)
            return {
                'status': 'completed',
                'state': asdict(state),
            }

        # LangGraph mode (future-ready). Typed state can be added later.
        graph = StateGraph(MarketIntelligenceState)

        last = START
        for node_name, fn in nodes:
            graph.add_node(node_name, lambda s, _fn=fn: _fn(s))
            if last == START:
                graph.add_edge(START, node_name)
            else:
                graph.add_edge(last, node_name)
            last = node_name
        graph.add_edge(last, END)

        compiled = graph.compile()
        final_state = await compiled.ainvoke(state)

        return {
            'status': 'completed',
            'state': asdict(final_state),
        }

