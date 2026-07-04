from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from src.rag.ingest_handbook import EMBEDDING_MODEL_NAME, INDEX_PATH

_model: SentenceTransformer | None = None
_embeddings: np.ndarray | None = None
_titles: list[str] | None = None
_texts: list[str] | None = None


def _load_index() -> None:
    global _embeddings, _titles, _texts

    if not Path(INDEX_PATH).exists():
        _embeddings, _titles, _texts = np.empty((0, 0)), [], []
        return

    data = np.load(INDEX_PATH, allow_pickle=True)
    _embeddings = data["embeddings"]
    _titles = data["titles"].tolist()
    _texts = data["texts"].tolist()


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return _model


def retrieve(query: str, top_k: int = 3) -> list[dict]:
    if _embeddings is None:
        _load_index()

    if _embeddings.size == 0:
        return []

    query_embedding = _get_model().encode([query], normalize_embeddings=True)[0]
    scores = _embeddings @ query_embedding

    top_indices = np.argsort(scores)[::-1][:top_k]

    return [
        {"title": _titles[i], "text": _texts[i], "score": float(scores[i])}
        for i in top_indices
    ]
