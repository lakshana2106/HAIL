from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Float, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from backend.models.document import Base


class Competitor(Base):
    __tablename__ = 'competitors'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_name = Column(String(256), nullable=False, unique=True)
    website = Column(String(512), nullable=True)
    sector = Column(String(128), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    products = relationship('CompetitorProduct', back_populates='competitor', cascade='all, delete-orphan')
    events = relationship('CompetitorEvent', back_populates='competitor', cascade='all, delete-orphan')


class CompetitorProduct(Base):
    __tablename__ = 'competitor_products'
    __table_args__ = (Index('ix_comp_product_name', 'competitor_id', 'product_name'),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    competitor_id = Column(UUID(as_uuid=True), ForeignKey('competitors.id', ondelete='CASCADE'), nullable=False)
    product_name = Column(String(512), nullable=False)
    category = Column(String(256), nullable=True)
    interest_rate = Column(Float, nullable=True)
    pricing_info = Column(JSONB, nullable=True)
    features = Column(JSONB, nullable=True)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    competitor = relationship('Competitor', back_populates='products')


class CompetitorEvent(Base):
    __tablename__ = 'competitor_events'
    __table_args__ = (Index('ix_comp_event_detected', 'competitor_id', 'detected_at'),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    competitor_id = Column(UUID(as_uuid=True), ForeignKey('competitors.id', ondelete='CASCADE'), nullable=False)
    event_type = Column(String(128), nullable=False)   # new_product | pricing_change | feature_addition | product_removal | strategic_announcement | scrape
    title = Column(String(1024), nullable=False)
    description = Column(Text, nullable=True)
    detected_at = Column(DateTime, default=datetime.utcnow)

    competitor = relationship('Competitor', back_populates='events')
