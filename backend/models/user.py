from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, String
from sqlalchemy.dialects.postgresql import UUID

from backend.models.document import Base


class User(Base):
    __tablename__ = 'users'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Existing schema.sql columns (do not remove)
    name = Column(String(120), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default='analyst')

    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # New auth/OAuth columns will be added via Alembic (migration 0010)
    # Kept here as nullable so ORM remains compatible before migration is applied.
    # full_name maps to the OAuth-friendly display name.
    full_name = Column(String(120), nullable=True)

    # google_id stores the Google subject identifier from the ID token.
    google_id = Column(String(255), nullable=True, unique=True)

    last_login_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)

