from __future__ import annotations

import json
import os
import logging
from typing import Any, Dict, List

import requests

logger = logging.getLogger(__name__)

# ─── Configuration ────────────────────────────────────────────────────────────
# Primary: GROQ_API_KEY / GROQ_ENDPOINT (OpenAI-compatible format)
# Fallback: GEMINI_API_KEY / GEMINI_ENDPOINT (simple prompt format)

LLM_API_KEY = os.getenv('GROQ_API_KEY') or os.getenv('GEMINI_API_KEY')
LLM_ENDPOINT = os.getenv('GROQ_ENDPOINT') or os.getenv('GEMINI_ENDPOINT')
LLM_MODEL = os.getenv('LLM_MODEL', 'llama-3.3-70b-versatile')

# If user provided GROQ_ENDPOINT but it doesn't end with /chat/completions, append it
_IS_GROQ = bool(os.getenv('GROQ_API_KEY') or os.getenv('GROQ_ENDPOINT'))


def _call_gemini(prompt: str) -> str:
    """Call the configured LLM endpoint.

    Supports two modes:
      - **Groq** (OpenAI-compatible): reads GROQ_API_KEY + GROQ_ENDPOINT
      - **Gemini** (legacy): reads GEMINI_API_KEY + GEMINI_ENDPOINT (simple prompt format)

    All 9 downstream callers pass a prompt string and expect a text string back.
    This function handles the format conversion transparently.

    Raises RuntimeError if neither key/endpoint pair is configured.
    """
    if not LLM_ENDPOINT or not LLM_API_KEY:
        raise RuntimeError(
            'LLM not configured. Set GROQ_API_KEY + GROQ_ENDPOINT (recommended) '
            'or GEMINI_API_KEY + GEMINI_ENDPOINT (legacy).'
        )

    headers = {'Authorization': f'Bearer {LLM_API_KEY}', 'Content-Type': 'application/json'}

    if _IS_GROQ:
        # OpenAI-compatible chat completions format (what Groq expects)
        endpoint = LLM_ENDPOINT
        if '/chat/completions' not in endpoint:
            endpoint = endpoint.rstrip('/') + '/chat/completions'
        payload = {
            'model': LLM_MODEL,
            'messages': [{'role': 'user', 'content': prompt}],
            'max_tokens': 4096,
        }
        resp = requests.post(endpoint, json=payload, headers=headers, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        return data.get('choices', [{}])[0].get('message', {}).get('content', '')
    else:
        # Legacy Gemini format
        payload = {'prompt': prompt, 'max_tokens': 4096}
        resp = requests.post(LLM_ENDPOINT, json=payload, headers=headers, timeout=60)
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
