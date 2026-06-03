from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    ForeignKey,
    Text,
    Float,
    JSON,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class Document(Base):
    __tablename__ = 'documents'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(512), nullable=False)
    filename = Column(String(512), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    # NOTE: "metadata" is a reserved attribute name for SQLAlchemy declarative classes.
    # Keep the DB column name as "metadata" to avoid a schema-breaking migration.
    extra = Column('metadata', JSON, nullable=True)


    chunks = relationship('DocumentChunk', back_populates='document')


class DocumentChunk(Base):
    __tablename__ = 'document_chunks'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey('documents.id', ondelete='CASCADE'), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    qdrant_id = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship('Document', back_populates='chunks')


# Other domain models


class RiskAlert(Base):
    __tablename__ = 'risk_alerts'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    risk_type = Column(String(256), nullable=False)
    severity = Column(String(64), nullable=True)
    description = Column(Text, nullable=True)
    source = Column(String(256), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class RegulatoryUpdate(Base):
    __tablename__ = 'regulatory_updates'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(1024), nullable=False)
    authority = Column(String(256), nullable=True)
    publication_date = Column(DateTime, nullable=True)
    summary = Column(Text, nullable=True)
    impact_level = Column(String(64), nullable=True)


class ExecutiveReport(Base):
    __tablename__ = 'executive_reports'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(1024), nullable=False)
    generated_at = Column(DateTime, default=datetime.utcnow)
    content = Column(Text, nullable=True)
    # NOTE: "metadata" is a reserved attribute name for SQLAlchemy declarative classes.
    # Keep the DB column name as "metadata".
    extra = Column('metadata', JSON, nullable=True)

