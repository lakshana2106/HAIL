from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class CompetitorSyncRequest(BaseModel):
    company_name: str
    website: str
    sector: Optional[str] = None
    description: Optional[str] = None


class CompetitorProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    product_name: str
    category: Optional[str] = None
    interest_rate: Optional[float] = None
    pricing_info: Optional[Dict[str, Any]] = None
    features: Optional[List[Any]] = None
    last_updated: Optional[datetime] = None


class CompetitorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    company_name: str
    website: Optional[str] = None
    sector: Optional[str] = None
    description: Optional[str] = None
    created_at: Optional[datetime] = None
    products: List[CompetitorProductOut] = []


class CompetitorEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    competitor_id: str
    event_type: str
    title: str
    description: Optional[str] = None
    detected_at: Optional[datetime] = None


class CompetitorSyncResult(BaseModel):
    company: str
    products_found: int
    events_generated: int
    products: List[str] = []


class CompetitorAnalysisRequest(BaseModel):
    competitor_id: str


class CompetitorAnalysisOut(BaseModel):
    competitor: str
    market_position: str = ''
    feature_gaps: List[str] = []
    pricing_insights: List[str] = []
    opportunities: List[str] = []
    threats: List[str] = []
    recommendations: List[str] = []
