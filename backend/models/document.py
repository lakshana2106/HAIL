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

    id = Column(String(36), primary_key=True, default=uuid.uuid4)
    title = Column(String(512), nullable=False)
    filename = Column(String(512), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    # NOTE: "metadata" is a reserved attribute name for SQLAlchemy declarative classes.
    # Keep the DB column name as "metadata" to avoid a schema-breaking migration.
    extra = Column('metadata', JSON, nullable=True)


    chunks = relationship('DocumentChunk', back_populates='document')


class DocumentChunk(Base):
    __tablename__ = 'document_chunks'

    id = Column(String(36), primary_key=True, default=uuid.uuid4)
    document_id = Column(String(36), ForeignKey('documents.id', ondelete='CASCADE'), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    qdrant_id = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship('Document', back_populates='chunks')

