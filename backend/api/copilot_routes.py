from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from backend.db.database import get_db
from backend.services.gemini_service import _call_gemini
from backend.services.rag_service import rag_query
from backend.services.risk_analysis_service import _extract_first_json

router = APIRouter()
logger = logging.getLogger(__name__)


class CopilotChatRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None


class CopilotChatResponse(BaseModel):
    reply: str
    sources: List[Dict[str, Any]] = []
    intent: str


@router.post('/copilot/chat', response_model=CopilotChatResponse)
async def copilot_chat(payload: CopilotChatRequest, db: AsyncSession = Depends(get_db)):
    """AI Executive Copilot chat endpoint."""
    user_query = payload.message
    
    # 1. Intent Detection
    intent_prompt = f"""
    Analyze the user query and detect the primary intent for a banking executive assistant.
    Query: "{user_query}"
    
    Possible Intents:
    - risk_lookup: Asking about market or compliance risks
    - competitor_intelligence: Asking about what competitors are doing
    - trend_analysis: Asking about market trends or forecasts
    - generic: General questions or chitchat
    
    Return ONLY JSON: {{"intent": "..."}}
    """
    try:
        intent_raw = _call_gemini(intent_prompt)
        intent_parsed = _extract_first_json(intent_raw)
        intent = intent_parsed.get('intent', 'generic')
    except:
        intent = 'generic'
        
    # 2. RAG Retrieval
    rag_results = await rag_query(db, user_query, top_k=3)
    sources = rag_results.get('results', [])
    context_text = "\n".join([s.get('text', '') for s in sources])
    
    # 3. Final Gemini Answer
    answer_prompt = f"""
    You are the MarketMind AI Executive Copilot, an expert banking advisor.
    
    User Query: "{user_query}"
    Detected Intent: {intent}
    Retrieved Context (from knowledge base):
    {context_text}
    
    Provide a professional, data-driven response to the executive. 
    If the context doesn't have the answer, use your internal knowledge about the current banking landscape in 2026.
    Keep the tone executive, concise, and actionable.
    """
    
    try:
        reply = _call_gemini(answer_prompt)
    except Exception as exc:
        logger.error('Copilot failed: %s', exc)
        reply = "I apologize, but I am having trouble processing your request at the moment. Please try again shortly."
        
    return CopilotChatResponse(
        reply=reply,
        sources=sources,
        intent=intent
    )
