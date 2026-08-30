"""
وحدة توليد المتجهات الدلالية (SRIE Embedding Generator)
"""

from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer
from srie.config import DEFAULT_SBERT_MODEL, FALLBACK_SBERT_MODEL


class EmbeddingService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
            cls._instance._init_model()
        return cls._instance

    def _init_model(self):
        try:
            print(f"[SRIE Embedder] Loading model: {DEFAULT_SBERT_MODEL} ...")
            self._model = SentenceTransformer(DEFAULT_SBERT_MODEL)
            print(f"[SRIE Embedder] Successfully loaded: {DEFAULT_SBERT_MODEL}")
        except Exception as e:
            print(f"[SRIE Embedder Warning] Failed primary model: {e}")
            try:
                self._model = SentenceTransformer(FALLBACK_SBERT_MODEL)
            except Exception as ex:
                print(f"[SRIE Embedder Error] Fallback model failed: {ex}")
                self._model = None

    def generate_embedding(self, text: Union[str, List[str]]) -> np.ndarray:
        if self._model is None or not text:
            return np.array([])

        try:
            embeddings = self._model.encode(text, convert_to_numpy=True, show_progress_bar=False)
            return embeddings
        except Exception as e:
            print(f"[SRIE Embedder Error] Encoding failed: {e}")
            return np.array([])


# كائن عام جاهز للاستخدام مباشرة
embedder = EmbeddingService()