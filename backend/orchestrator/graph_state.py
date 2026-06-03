from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class MarketIntelligenceState:
    # Signals from each agent
    news_signals: List[Dict[str, Any]] = field(default_factory=list)
    competitor_signals: List[Dict[str, Any]] = field(default_factory=list)
    sentiment_signals: List[Dict[str, Any]] = field(default_factory=list)
    regulatory_signals: List[Dict[str, Any]] = field(default_factory=list)
    trend_signals: List[Dict[str, Any]] = field(default_factory=list)
    risk_signals: List[Dict[str, Any]] = field(default_factory=list)

    # Final report payload (ExecutiveReportOut-compatible dict)
    report: Optional[Dict[str, Any]] = None

    # Execution telemetry
    execution_log: List[Dict[str, Any]] = field(default_factory=list)

