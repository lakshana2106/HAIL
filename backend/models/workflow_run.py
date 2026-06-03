from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB

from backend.models.document import Base


class WorkflowRun(Base):
    __tablename__ = 'workflow_runs'

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    started_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    status = Column(String(40), nullable=False, default='running')
    execution_log = Column(JSONB, nullable=False, default=list)
    generated_report_id = Column(PG_UUID(as_uuid=True), nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


