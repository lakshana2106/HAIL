from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class NewsArticleIngest(BaseModel):
    title: str
    source: Optional[str] = None
    url: Optional[str] = None
    content: Optional[str] = None
    published_date: Optional[datetime] = None
    category_hint: Optional[str] = None


class NewsEntityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    entity_name: str
    entity_type: str


class NewsEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    article_id: str
    event_type: str
    title: str
    summary: Optional[str] = None
    impact_level: Optional[str] = None
    detected_at: Optional[datetime] = None


class NewsArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    source: Optional[str] = None
    url: Optional[str] = None
    content: Optional[str] = None
    published_date: Optional[datetime] = None
    category: Optional[str] = None
    sentiment: Optional[str] = None
    impact_score: Optional[float] = None
    created_at: Optional[datetime] = None
    entities: List[NewsEntityOut] = []
    events: List[NewsEventOut] = []


class NewsSyncResult(BaseModel):
    inserted: int
    skipped: int
    sources_collected: int


class NewsAnalysisRequest(BaseModel):
    article_id: str


class NewsAnalysisOut(BaseModel):
    summary: str = ''
    impact_level: str = 'Medium'
    affected_entities: List[str] = []
    opportunities: List[str] = []
    risks: List[str] = []
    recommendations: List[str] = []


class SourceStatOut(BaseModel):
    source: Optional[str]
    count: int


class TrendingTopicOut(BaseModel):
    entity: str
    type: str
    mentions: int
