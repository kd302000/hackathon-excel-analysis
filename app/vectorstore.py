from typing import List, Dict, Any
import numpy as np
from sentence_transformers import SentenceTransformer

class InMemoryVectorStore:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.embeddings = None
        self.texts: List[str] = []
        self.pages: List[int] = []

    def add_texts(self, items: List[Dict[str, Any]]):
        # items: [{"text":..., "page":...}]
        texts = [it["text"] for it in items]
        embs = self.model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
        if self.embeddings is None:
            self.embeddings = embs
        else:
            self.embeddings = np.vstack([self.embeddings, embs])
        self.texts.extend(texts)
        self.pages.extend([it.get("page") for it in items])

    def search(self, query: str, k: int = 5):
        q = self.model.encode([query], normalize_embeddings=True, convert_to_numpy=True)[0]
        sims = self.embeddings @ q  # cosine since both normalized
        idxs = np.argsort(-sims)[:k]
        results = []
        for idx in idxs:
            results.append({
                "score": float(sims[idx]),
                "text": self.texts[idx],
                "page": int(self.pages[idx]) if self.pages[idx] is not None else None
            })
        return results
