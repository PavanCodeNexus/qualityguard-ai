"""
QualityGuard AI - Sentence Transformer Embeddings
"""
import logging
from typing import List

logger = logging.getLogger(__name__)

_model = None
MODEL_NAME = "all-MiniLM-L6-v2"


def _get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            logger.info(f"[Embeddings] Loading SentenceTransformer: {MODEL_NAME}")
            _model = SentenceTransformer(MODEL_NAME)
            logger.info("[Embeddings] Model ready")
        except ImportError:
            logger.error("[Embeddings] sentence-transformers not installed")
            raise
    return _model


def embed_texts(texts: List[str]) -> List[List[float]]:
    """Return a list of embedding vectors for the given texts."""
    model = _get_model()
    vectors = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return vectors.tolist()


def embed_query(query: str) -> List[float]:
    """Return a single embedding vector for a query string."""
    model = _get_model()
    vec = model.encode([query], show_progress_bar=False, convert_to_numpy=True)
    return vec[0].tolist()
