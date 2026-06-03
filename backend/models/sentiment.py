from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, Float, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from backend.models.document import Base


class CustomerReview(Base):
    __tablename__ = 'customer_reviews'
    __table_args__ = (
        Index('ix_review_company', 'company_name'),
        Index('ix_review_source', 'source'),
        Index('ix_review_date', 'review_date'),
        {'extend_existing': True},
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_name = Column(String(256), nullable=False)
    source = Column(String(64), nullable=False)          # Google Play | App Store | CSV | Manual
    rating = Column(Float, nullable=True)
    review_text = Column(Text, nullable=False)
    review_hash = Column(String(64), nullable=True)      # SHA-256 for dedup
    review_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    sentiment = relationship('ReviewSentiment', back_populates='review', uselist=False, cascade='all, delete-orphan')


class ReviewSentiment(Base):
    __tablename__ = 'review_sentiments'
    __table_args__ = (
        Index('ix_sent_review', 'review_id'),
        Index('ix_sent_label', 'sentiment'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    review_id = Column(UUID(as_uuid=True), ForeignKey('customer_reviews.id', ondelete='CASCADE'), nullable=False, unique=True)
    sentiment = Column(String(32), nullable=False)        # positive | neutral | negative
    confidence_score = Column(Float, nullable=True)       # 0.0 – 1.0
    detected_topics = Column(JSONB, nullable=True)        # ["UPI", "Mobile App", ...]
    created_at = Column(DateTime, default=datetime.utcnow)

    review = relationship('CustomerReview', back_populates='sentiment')


class SentimentInsight(Base):
    __tablename__ = 'sentiment_insights'
    __table_args__ = (
        Index('ix_insight_company', 'company_name'),
        Index('ix_insight_generated', 'generated_at'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_name = Column(String(256), nullable=False)
    summary = Column(Text, nullable=True)
    overall_sentiment = Column(String(32), nullable=True)
    positive_themes = Column(JSONB, nullable=True)        # ["Fast UPI", "Easy onboarding", ...]
    negative_themes = Column(JSONB, nullable=True)
    emerging_issues = Column(JSONB, nullable=True)
    recommendations = Column(JSONB, nullable=True)
    review_count = Column(String(16), nullable=True)      # stored as string for flexibility
    generated_at = Column(DateTime, default=datetime.utcnow)
