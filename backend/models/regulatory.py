from __future__ import annotations

from datetime import datetime
import uuid
from sqlalchemy import Column, String, DateTime, JSON, Integer
from sqlalchemy.dialects.postgresql import UUID

from backend.models.document import Base


class RegulatoryAnalysis(Base):
    __tablename__ = 'regulatory_analyses'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(String(64), nullable=True)
    title = Column(String(1024), nullable=False)
    summary = Column(String(4000), nullable=True)
    impact_analysis = Column(String(8000), nullable=True)
    affected_areas = Column(JSON, nullable=True)
    compliance_risks = Column(JSON, nullable=True)
    recommended_actions = Column(JSON, nullable=True)
    risk_score = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
