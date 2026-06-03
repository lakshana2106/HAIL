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
from backend.agents.forecast_agent import ForecastAgent
from backend.schemas.agent_schema import AgentMessage, AgentMessageType, AgentInsight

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
      News -> Competitor -> Risk -> Forecast -> Executive

    Agent Collaboration: Agents pass AgentMessage insights downstream.
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run(self, *, report_title: str = 'MarketMind AI 2.0 Autonomous Report', report_type: str = 'Executive') -> Dict[str, Any]:
        state = MarketIntelligenceState()
        state.execution_log = []
        state.agent_messages = []

        async def news_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = NewsAgent(self.db)
            result = await agent.generate_signals()
            s.news_signals = result.get('high_impact_articles', [])
            
            # Collaboration: Pass news facts downstream
            s.agent_messages.append({
                'message_type': 'insight',
                'payload': {
                    'source_agent': 'News Agent',
                    'insight_text': f"Detected {len(s.news_signals)} high-impact market events."
                }
            })
            return s

        async def competitor_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = CompetitorAgent(self.db)
            events = await agent.detect_changes()
            s.competitor_signals = events
            
            # Collaboration: Add competitor context
            s.agent_messages.append({
                'message_type': 'insight',
                'payload': {
                    'source_agent': 'Competitor Agent',
                    'insight_text': f"Identified {len(events)} competitor product launches or strategic shifts."
                }
            })
            return s

        async def risk_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = RiskAgent(self.db)
            res = await agent.run(top_k_signals=200)
            s.risk_signals = [res]
            
            # Collaboration: High-level risk score
            s.agent_messages.append({
                'message_type': 'insight',
                'payload': {
                    'source_agent': 'Risk Agent',
                    'insight_text': f"Calculated market risk signals across {res.get('signals_collected')} data points."
                }
            })
            return s

        async def forecast_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = ForecastAgent(self.db)
            # Pass all current signals and messages to the forecaster
            forecast = await agent.run({
                'news_signals': s.news_signals,
                'competitor_signals': s.competitor_signals,
                'regulatory_signals': s.regulatory_signals,
                'sentiment_signals': s.sentiment_signals,
                'trend_signals': s.trend_signals
            })
            s.forecast_signals = forecast
            
            s.agent_messages.append({
                'message_type': 'insight',
                'payload': {
                    'source_agent': 'Forecast Agent',
                    'insight_text': f"Generated {forecast.get('market_prediction', 'stable')} market forecast with {int(forecast.get('confidence', 0)*100)}% confidence."
                }
            })
            return s

        async def executive_node(s: MarketIntelligenceState) -> MarketIntelligenceState:
            agent = ExecutiveReportAgent(self.db)
            # In AI 2.0, the Executive Agent synthesizes all messages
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
            ('risk_node', risk_node),
            ('forecast_node', forecast_node),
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

