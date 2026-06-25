from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .chunking import Chunk


class VectorStore:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(
            [f"{chunk.heading}\n{chunk.text}" for chunk in chunks]
        )

    def search(self, query: str, top_k: int = 4) -> list[tuple[Chunk, float]]:
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix).ravel()
        ranked = scores.argsort()[::-1][:top_k]
        return [(self.chunks[index], float(scores[index])) for index in ranked]

    def dump(self, path: Path) -> None:
        payload = {
            "kind": "tfidf-vector-store",
            "chunks": [asdict(chunk) for chunk in self.chunks],
            "note": "Vectors are rebuilt at runtime; chunk metadata is persisted for inspection.",
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
