from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy import JSON as JSONB, String as PG_UUID
from sqlalchemy.orm import relationship

from backend.models.document import Base


class RiskAlert(Base):
    __tablename__ = 'risk_alerts'

    id = Column(PG_UUID(36), primary_key=True, default=uuid.uuid4)

    # Requested columns
    risk_type = Column(String(120), nullable=False)
    severity = Column(String(40), nullable=False)
    risk_score = Column(Integer, nullable=False)
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=True)

    impact_assessment = Column(Text, nullable=True)
    recommendations = Column(JSONB, nullable=True)  # array

    status = Column(String(40), nullable=False, default='open')

    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Optional: store confidence on alert (not in SQL requirement but helpful)
    confidence_score = Column(Float, nullable=True)

