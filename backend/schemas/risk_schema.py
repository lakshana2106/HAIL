from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


RiskSeverity = Literal['Low', 'Medium', 'High', 'Critical']


class RiskAnalyzeRequest(BaseModel):
    """Trigger collection + detection across all intelligence sources."""

    # Optional knobs for future LangGraph orchestration
    company_context: Optional[str] = None
    top_k_signals: int = Field(default=200, ge=1, le=2000)


class RiskSignalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    source_type: str
    source_id: Optional[str] = None
    signal_text: str
    signal_weight: Optional[float] = None
    created_at: Optional[datetime] = None


class RiskAlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    risk_type: str
    severity: RiskSeverity
    risk_score: int
    title: str
    description: Optional[str] = None
    impact_assessment: Optional[str] = None
    recommendations: Optional[List[str]] = None
    status: str
    confidence_score: Optional[float] = None
    created_at: Optional[datetime] = None


class RiskDashboardHeatmapItem(BaseModel):
    risk_category: str
    severity: RiskSeverity
    count: int
    avg_risk_score: float


class RiskHeatmapResponse(BaseModel):
    items: List[RiskDashboardHeatmapItem]


class RiskLeaderboardItem(BaseModel):
    rank: int
    risk_type: str
    severity: RiskSeverity
    risk_score: int
    confidence_score: float = 0.0
    title: str


class RiskLeaderboardResponse(BaseModel):
    items: List[RiskLeaderboardItem]


class SeverityDistributionResponse(BaseModel):
    distribution: Dict[RiskSeverity, int]


class RiskTimelinePoint(BaseModel):
    period: str  # e.g. YYYY-MM-DD
    count: int
    avg_risk_score: float


class RiskTimelineResponse(BaseModel):
    points: List[RiskTimelinePoint]


class CriticalAlertsResponse(BaseModel):
    items: List[RiskAlertOut]


class RiskAnalyzeRunResult(BaseModel):
    alert_id: Optional[str] = None
    alerts_created: int = 0
    signals_collected: int = 0
    signals_detected: int = 0
    processed_risk_types: List[str] = []


class GeminiRiskAnalysis(BaseModel):
    """Structured JSON Gemini is expected to return."""

    risk_type: str
    summary: str
    impact_assessment: str
    affected_areas: List[str] = []
    recommendations: List[str] = []
    priority: str


class RiskDetailResponse(BaseModel):
    """Frontend-ready response for GET /api/risks/{id}."""

    alert: RiskAlertOut
    recent_signals: List[RiskSignalOut] = []


class RisksListResponse(BaseModel):
    data: List[RiskAlertOut]
    meta: Dict[str, Any]

