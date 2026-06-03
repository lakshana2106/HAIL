from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.sqlite import JSON
from backend.models.document import Base


class AgentRecommendation(Base):
    """Stores agent-proposed decisions for human-in-the-loop validation."""
    __tablename__ = 'agent_recommendations'

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_source = Column(String(128), nullable=False)
    recommendation_text = Column(Text, nullable=False)
    status = Column(String(40), nullable=False, default='pending')  # pending, approved, rejected
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    metadata_json = Column(JSON, nullable=True)

