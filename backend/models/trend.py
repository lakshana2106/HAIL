from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, Float, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from backend.models.document import Base


class MarketTrend(Base):
    __tablename__ = 'market_trends'
    __table_args__ = (
        Index('ix_trend_score', 'trend_score'),
        Index('ix_trend_category', 'trend_category'),
        Index('ix_trend_created', 'created_at'),
        {'extend_existing': True},
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trend_name = Column(String(256), nullable=False, unique=True)
    trend_category = Column(String(128), nullable=True)      # Technology | Regulatory | Customer | Product | Market
    trend_score = Column(Float, nullable=True)               # 0.0 – 1.0  composite signal strength
    growth_rate = Column(Float, nullable=True)               # % growth over rolling window
    confidence_score = Column(Float, nullable=True)          # 0.0 – 1.0  multi-source agreement
    summary = Column(Text, nullable=True)
    opportunities = Column(JSONB, nullable=True)
    risks = Column(JSONB, nullable=True)
    recommendations = Column(JSONB, nullable=True)
    market_impact = Column(Text, nullable=True)
    detected_date = Column(DateTime, nullable=True)          # kept for backward compat
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    signals = relationship('TrendSignal', back_populates='trend', cascade='all, delete-orphan')


class TrendSignal(Base):
    __tablename__ = 'trend_signals'
    __table_args__ = (
        Index('ix_signal_trend', 'trend_id'),
        Index('ix_signal_source', 'source_type'),
        Index('ix_signal_created', 'created_at'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trend_id = Column(UUID(as_uuid=True), nullable=False)    # FK-less intentionally — signals may arrive before trend is created
    source_type = Column(String(64), nullable=False)         # news | competitor | sentiment | regulatory
    source_id = Column(String(256), nullable=True)           # uuid or sample-data id of originating record
    signal_text = Column(Text, nullable=False)
    signal_weight = Column(Float, nullable=True)             # 0.0 – 1.0
    created_at = Column(DateTime, default=datetime.utcnow)

    trend = relationship('MarketTrend', back_populates='signals', foreign_keys=[trend_id],
                         primaryjoin='TrendSignal.trend_id == MarketTrend.id')
