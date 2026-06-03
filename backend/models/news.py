from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, Float, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from backend.models.document import Base


class NewsArticle(Base):
    __tablename__ = 'news_articles'
    __table_args__ = (
        Index('ix_news_url', 'url', unique=True),
        Index('ix_news_published', 'published_date'),
        Index('ix_news_category', 'category'),
        {'extend_existing': True},
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(1024), nullable=False)
    source = Column(String(256), nullable=True)
    url = Column(String(2048), nullable=True)
    content = Column(Text, nullable=True)
    content_hash = Column(String(64), nullable=True)          # SHA-256 of title+content for dedup
    published_date = Column(DateTime, nullable=True)
    category = Column(String(128), nullable=True)             # Product Launch | Regulation | Partnership …
    sentiment = Column(String(32), nullable=True)             # positive | neutral | negative
    impact_score = Column(Float, nullable=True)               # 0.0 – 1.0
    created_at = Column(DateTime, default=datetime.utcnow)

    entities = relationship('NewsEntity', back_populates='article', cascade='all, delete-orphan')
    events = relationship('NewsEvent', back_populates='article', cascade='all, delete-orphan')


class NewsEntity(Base):
    __tablename__ = 'news_entities'
    __table_args__ = (
        Index('ix_entity_article', 'article_id'),
        Index('ix_entity_name', 'entity_name'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    article_id = Column(UUID(as_uuid=True), ForeignKey('news_articles.id', ondelete='CASCADE'), nullable=False)
    entity_name = Column(String(256), nullable=False)
    entity_type = Column(String(64), nullable=False)          # Bank | FinTech | Product | Technology | Regulation | Organization

    article = relationship('NewsArticle', back_populates='entities')


class NewsEvent(Base):
    __tablename__ = 'news_events'
    __table_args__ = (
        Index('ix_news_event_detected', 'detected_at'),
        Index('ix_news_event_type', 'event_type'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    article_id = Column(UUID(as_uuid=True), ForeignKey('news_articles.id', ondelete='CASCADE'), nullable=False)
    event_type = Column(String(128), nullable=False)          # Product Launch | Partnership | Acquisition | Funding Round | Regulation | Security Incident | Market Expansion
    title = Column(String(1024), nullable=False)
    summary = Column(Text, nullable=True)
    impact_level = Column(String(32), nullable=True)          # High | Medium | Low
    detected_at = Column(DateTime, default=datetime.utcnow)

    article = relationship('NewsArticle', back_populates='events')
