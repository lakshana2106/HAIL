from __future__ import annotations

import os
import logging
from typing import Dict, Any, List

import requests

logger = logging.getLogger(__name__)


GEMINI_ENDPOINT = os.getenv('GEMINI_ENDPOINT')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')


def _call_gemini(prompt: str) -> str:
    """Call a Gemini-like REST endpoint. This is a thin wrapper — configure GEMINI_ENDPOINT and GEMINI_API_KEY.

    If the endpoint is not configured, raises RuntimeError. In development this can be mocked.
    """
    if not GEMINI_ENDPOINT or not GEMINI_API_KEY:
        raise RuntimeError('Gemini not configured. Set GEMINI_ENDPOINT and GEMINI_API_KEY')

    headers = {'Authorization': f'Bearer {GEMINI_API_KEY}', 'Content-Type': 'application/json'}
    payload = {'prompt': prompt, 'max_tokens': 1024}
    resp = requests.post(GEMINI_ENDPOINT, json=payload, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data.get('text') or data.get('response') or ''


def generate_regulatory_analysis(context_chunks: List[str], query: str) -> Dict[str, Any]:
    """Generate a structured regulatory analysis using Gemini.

    If Gemini is not available, return a simple heuristic summary.
    """
    sample_text = '\n---\n'.join(context_chunks[:10])
    prompt = f"""
You are a regulatory intelligence assistant for banking executives.
Given the query: {query}
And the following context (document chunks):
{sample_text}

Produce a JSON object with keys: title, summary, impact_analysis, affected_areas (array), compliance_risks (array), recommended_actions (array), risk_score (1-10).
Make the output concise and executive-ready.
"""

    try:
        text = _call_gemini(prompt)
        # Attempt to parse JSON even if model returned text; naive approach: look for first { ... }
        import json
        try:
            parsed = json.loads(text)
            return parsed
        except Exception:
            # fallback: return the raw text inside summary
            return {'title': query, 'summary': text, 'impact_analysis': text, 'affected_areas': [], 'compliance_risks': [], 'recommended_actions': [], 'risk_score': 5}
    except Exception as e:
        logger.warning('Gemini call failed: %s', e)
        # Simple heuristic fallback: join contexts and produce truncated summary
        joined = '\n'.join(context_chunks)
        summary = joined[:1200] + ('...' if len(joined) > 1200 else '')
        return {'title': query, 'summary': summary, 'impact_analysis': summary, 'affected_areas': [], 'compliance_risks': [], 'recommended_actions': [], 'risk_score': 5}
