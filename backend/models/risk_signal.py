from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, String, Text
from sqlalchemy import JSON as JSONB, String as PG_UUID

from backend.models.document import Base


class RiskSignal(Base):
    __tablename__ = 'risk_signals'

    id = Column(PG_UUID(36), primary_key=True, default=uuid.uuid4)

    # Requested columns
    source_type = Column(String(64), nullable=False)  # regulatory | news | competitor | sentiment | trend
    source_id = Column(String(256), nullable=True)
    signal_text = Column(Text, nullable=False)
    signal_weight = Column(Float, nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

