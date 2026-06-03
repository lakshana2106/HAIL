from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class ReviewIngest(BaseModel):
    company_name: str
    source: str = 'Manual'
    rating: Optional[float] = None
    review_text: str
    review_date: Optional[datetime] = None


class ReviewSentimentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    sentiment: str
    confidence_score: Optional[float] = None
    detected_topics: Optional[List[str]] = None
    created_at: Optional[datetime] = None


class CustomerReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    company_name: str
    source: str
    rating: Optional[float] = None
    review_text: str
    review_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    sentiment: Optional[ReviewSentimentOut] = None


class TopicCount(BaseModel):
    topic: str
    count: int


class SentimentDistribution(BaseModel):
    distribution: Dict[str, int]
    percentages: Dict[str, float]
    total: int


class CompanyStatsOut(BaseModel):
    company_name: str
    total: int = 0
    analyzed: int = 0
    distribution: Optional[Dict[str, int]] = None
    sentiment_pct: Optional[Dict[str, float]] = None
    avg_rating: Optional[float] = None
    top_topics: List[TopicCount] = []


class SentimentInsightOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    company_name: str
    summary: Optional[str] = None
    overall_sentiment: Optional[str] = None
    positive_themes: Optional[List[str]] = None
    negative_themes: Optional[List[str]] = None
    emerging_issues: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    review_count: Optional[str] = None
    generated_at: Optional[datetime] = None


class AnalyzeRequest(BaseModel):
    company_name: str


class UploadResult(BaseModel):
    inserted: int
    skipped: int
    total_parsed: int


class BatchAnalyzeResult(BaseModel):
    processed: int
    company_name: Optional[str] = None
