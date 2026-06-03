from __future__ import annotations

import os
from typing import List

try:
    from sentence_transformers import SentenceTransformer
except Exception:  # pragma: no cover
    SentenceTransformer = None

_MODEL = None


def _get_model():
    global _MODEL
    if _MODEL is None:
        model_name = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
        if SentenceTransformer is None:
            raise RuntimeError('sentence-transformers not installed. Install sentence-transformers')
        _MODEL = SentenceTransformer(model_name)
    return _MODEL


def embed_texts(texts: List[str]) -> List[List[float]]:
    model = _get_model()
    embeddings = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return embeddings.tolist()


def embed_text(text: str) -> List[float]:
    return embed_texts([text])[0]
