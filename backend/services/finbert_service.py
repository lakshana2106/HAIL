from __future__ import annotations

import logging
from typing import Tuple

logger = logging.getLogger(__name__)

# ─── Lazy singleton ───────────────────────────────────────────────────────────

_pipeline = None
_FINBERT_MODEL = 'ProsusAI/finbert'


def _get_pipeline():
    global _pipeline
    if _pipeline is not None:
        return _pipeline
    try:
        from transformers import pipeline  # type: ignore
        logger.info('Loading FinBERT model: %s', _FINBERT_MODEL)
        _pipeline = pipeline(
            'text-classification',
            model=_FINBERT_MODEL,
            tokenizer=_FINBERT_MODEL,
            top_k=1,
            truncation=True,
            max_length=512,
        )
        logger.info('FinBERT loaded successfully')
    except Exception as exc:
        logger.warning('FinBERT unavailable (%s) — falling back to keyword rules', exc)
        _pipeline = None
    return _pipeline


# ─── Keyword fallback ─────────────────────────────────────────────────────────

_NEG_TERMS = [
    'fail', 'failed', 'failure', 'slow', 'poor', 'bad', 'issue', 'error', 'bug',
    'crash', 'unreliable', 'problem', 'worst', 'terrible', 'horrible', 'useless',
    'broken', 'unable', 'stuck', 'fraud', 'scam', 'cheat', 'lost', 'deducted',
    'refund', 'pending', 'declined', 'rejected', 'blocked', 'not working',
    'disappointed', 'frustrating', 'awful', 'annoying', 'delay', 'money',
]
_POS_TERMS = [
    'great', 'excellent', 'good', 'fast', 'easy', 'smooth', 'love', 'perfect',
    'best', 'amazing', 'awesome', 'helpful', 'quick', 'convenient', 'reliable',
    'seamless', 'instant', 'simple', 'nice', 'happy', 'satisfied', 'superb',
    'fantastic', 'wonderful', 'efficient', 'user friendly',
]


def _keyword_classify(text: str) -> Tuple[str, float]:
    lower = text.lower()
    pos = sum(1 for t in _POS_TERMS if t in lower)
    neg = sum(1 for t in _NEG_TERMS if t in lower)
    if neg > pos:
        conf = min(0.55 + neg * 0.05, 0.92)
        return 'negative', round(conf, 3)
    if pos > neg:
        conf = min(0.55 + pos * 0.05, 0.92)
        return 'positive', round(conf, 3)
    return 'neutral', 0.6


# FinBERT label → canonical label
_LABEL_MAP = {'positive': 'positive', 'negative': 'negative', 'neutral': 'neutral'}


def classify_sentiment(text: str) -> Tuple[str, float]:
    """Return (sentiment_label, confidence_score).

    Uses FinBERT when available, keyword rules otherwise.
    """
    pipe = _get_pipeline()
    if pipe is None:
        return _keyword_classify(text)

    try:
        result = pipe(text[:512])
        # transformers pipeline returns [[{'label': ..., 'score': ...}]] with top_k=1
        item = result[0][0] if isinstance(result[0], list) else result[0]
        label = _LABEL_MAP.get(item['label'].lower(), 'neutral')
        return label, round(float(item['score']), 4)
    except Exception as exc:
        logger.warning('FinBERT inference failed: %s', exc)
        return _keyword_classify(text)
