from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class TrendSignalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    source_type: str
    source_id: Optional[str] = None
    signal_text: str
    signal_weight: Optional[float] = None
    created_at: Optional[datetime] = None


class MarketTrendOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    trend_name: str
    trend_category: Optional[str] = None
    trend_score: Optional[float] = None
    growth_rate: Optional[float] = None
    confidence_score: Optional[float] = None
    summary: Optional[str] = None
    market_impact: Optional[str] = None
    opportunities: Optional[List[str]] = None
    risks: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    detected_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class TrendAnalyzeRequest(BaseModel):
    trend_id: Optional[str] = None     # analyze a specific trend
    trend_name: Optional[str] = None   # or by name


class TrendAnalysisOut(BaseModel):
    trend_name: str
    summary: str = ''
    market_impact: str = ''
    opportunities: List[str] = []
    risks: List[str] = []
    recommendations: List[str] = []


class TrendRunResult(BaseModel):
    trends_detected: int
    signals_collected: int
    top_trend: Optional[str] = None


class SignalBreakdown(BaseModel):
    source_type: str
    count: int


class TrendForecastOut(BaseModel):
    trend: str
    forecast_30d: float
    forecast_90d: float
    confidence_interval: List[float]
    history: List[float]
    category: str


class TrendLeaderboardItem(BaseModel):
    rank: int
    trend_name: str
    trend_category: Optional[str] = None
    trend_score: float
    growth_rate: float
    confidence_score: float
    signal_sources: List[str] = []
