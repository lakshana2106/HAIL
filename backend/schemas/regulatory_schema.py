from __future__ import annotations

from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel


class RegulatoryAnalyzeRequest(BaseModel):
    query: Optional[str]
    document_id: Optional[str]


class RegulatoryAnalysisOut(BaseModel):
    id: str
    title: str
    summary: Optional[str]
    impact_analysis: Optional[str]
    affected_areas: Optional[List[str]]
    compliance_risks: Optional[List[str]]
    recommended_actions: Optional[List[str]]
    risk_score: Optional[int]
    generated_at: Optional[datetime]
