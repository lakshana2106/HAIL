from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Literal

from pydantic import BaseModel, ConfigDict, Field


class ExecutiveReportType(str, Enum):
    EXECUTIVE = 'Executive'
    WEEKLY = 'Weekly'
    MONTHLY = 'Monthly'


class ExecutiveReportSummary(BaseModel):
    executive_summary: str
    market_overview: str
    risk_analysis: str


class ExecutiveReportGenerateRequest(BaseModel):
    title: Optional[str] = None
    report_type: ExecutiveReportType = ExecutiveReportType.EXECUTIVE
    # dashboard-oriented knobs
    include_opportunities: bool = True
    include_recommendations: bool = True


class ExecutiveReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    report_type: str

    executive_summary: Optional[str] = None
    market_overview: Optional[str] = None

    competitor_analysis: Optional[str] = None
    sentiment_analysis: Optional[str] = None
    regulatory_analysis: Optional[str] = None
    trend_analysis: Optional[str] = None
    risk_analysis: Optional[str] = None

    opportunities: List[Any] = []
    recommendations: List[Any] = []

    generated_at: Optional[datetime] = None


class ExecutiveReportListItem(BaseModel):
    id: str
    title: str
    report_type: str
    generated_at: Optional[datetime] = None


class ExecutiveReportOpportunityCard(BaseModel):
    title: str
    rationale: Optional[str] = None
    risk_level: Optional[str] = None


class ExecutiveReportRecommendationPanel(BaseModel):
    title: str
    action: str
    owner: Optional[str] = None
    timeline: Optional[str] = None


class ExecutiveReportDashboardResponse(BaseModel):
    executive_summary_cards: List[ExecutiveReportSummary] = []
    opportunity_cards: List[ExecutiveReportOpportunityCard] = []
    recommendation_panels: List[ExecutiveReportRecommendationPanel] = []
    report_timeline: List[ExecutiveReportListItem] = []


class ExecutiveReportGenerateResult(BaseModel):
    report: ExecutiveReportOut
    signals_used: Dict[str, Any] = Field(default_factory=dict)

