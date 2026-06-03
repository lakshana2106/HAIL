from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy import String, Text
from backend.models.document import Base


class ExecutiveReport(Base):
    __tablename__ = 'executive_reports'

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    title = Column(String(1024), nullable=False)
    report_type = Column(String(80), nullable=False, default='Executive')

    executive_summary = Column(Text, nullable=True)
    market_overview = Column(Text, nullable=True)

    competitor_analysis = Column(Text, nullable=True)
    sentiment_analysis = Column(Text, nullable=True)
    regulatory_analysis = Column(Text, nullable=True)
    trend_analysis = Column(Text, nullable=True)
    risk_analysis = Column(Text, nullable=True)

    # Requested as JSONB
    opportunities = Column(JSON, nullable=False, default=list)
    recommendations = Column(JSON, nullable=False, default=list)

    generated_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)

