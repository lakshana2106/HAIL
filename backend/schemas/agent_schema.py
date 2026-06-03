from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AgentMessageType(str, Enum):
    INSIGHT = 'insight'
    DECISION = 'decision'
    FACT = 'fact'


class AgentInsight(BaseModel):
    source_agent: str
    target_agent: Optional[str] = None
    insight_text: str
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AgentDecision(BaseModel):
    agent_name: str
    proposed_action: str
    rationale: str
    risk_level: str = 'Low'
    requires_approval: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AgentMessage(BaseModel):
    message_type: AgentMessageType
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    payload: Any  # AgentInsight or AgentDecision or dict
    
