# src/vectorstore/faiss_store.py
import uuid
import json
import faiss
import numpy as np
from pathlib import Path
from typing import Any


class FAISSStore:
    def __init__(self, dimension: int = 384, index_path: str | None = None):
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)  # Inner product (cosine after normalization)
        self.documents: list[str] = []
        self.metadatas: list[dict[str, Any]] = []
        self.ids: list[str] = []
        self.index_path = index_path

    def _normalize(self, embeddings: list[list[float]]) -> np.ndarray:
        arr = np.array(embeddings, dtype=np.float32)
        faiss.normalize_L2(arr)
        return arr

    async def add_documents(
        self,
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
        documents: list[str]
    ) -> list[str]:
        new_ids = [str(uuid.uuid4()) for _ in embeddings]
        normalized = self._normalize(embeddings)

        self.index.add(normalized)
        self.ids.extend(new_ids)
        self.metadatas.extend(metadatas)
        self.documents.extend(documents)

        return new_ids

    async def search(
        self,
        query_embedding: list[float],
        k: int = 5,
        score_threshold: float = 0.0
    ) -> list[dict[str, Any]]:
        if self.index.ntotal == 0:
            return []

        query = self._normalize([query_embedding])
        scores, indices = self.index.search(query, min(k, self.index.ntotal))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1 or score < score_threshold:
                continue
            results.append({
                "id": self.ids[idx],
                "score": float(score),
                "document": self.documents[idx],
                "metadata": self.metadatas[idx]
            })

        return results

    async def delete(self, ids: list[str]) -> None:
        indices_to_keep = [i for i, id_ in enumerate(self.ids) if id_ not in ids]

        if not indices_to_keep:
            self.index = faiss.IndexFlatIP(self.dimension)
            self.ids = []
            self.metadatas = []
            self.documents = []
            return

        # Rebuild index
        all_embeddings = self.index.reconstruct_n(0, self.index.ntotal)
        kept_embeddings = np.array([all_embeddings[i] for i in indices_to_keep], dtype=np.float32)

        self.index = faiss.IndexFlatIP(self.dimension)
        self.index.add(kept_embeddings)

        self.ids = [self.ids[i] for i in indices_to_keep]
        self.metadatas = [self.metadatas[i] for i in indices_to_keep]
        self.documents = [self.documents[i] for i in indices_to_keep]

    def count(self) -> int:
        return self.index.ntotal

    async def save(self, path: str | None = None) -> None:
        save_path = path or self.index_path
        if not save_path:
            return

        save_dir = Path(save_path)
        save_dir.mkdir(parents=True, exist_ok=True)

        faiss.write_index(self.index, str(save_dir / "index.faiss"))
        with open(save_dir / "metadata.json", "w") as f:
            json.dump({
                "ids": self.ids,
                "documents": self.documents,
                "metadatas": self.metadatas,
                "dimension": self.dimension
            }, f)

    async def load(self, path: str | None = None) -> None:
        load_path = path or self.index_path
        if not load_path:
            return

        load_dir = Path(load_path)
        self.index = faiss.read_index(str(load_dir / "index.faiss"))

        with open(load_dir / "metadata.json") as f:
            data = json.load(f)
            self.ids = data["ids"]
            self.documents = data["documents"]
            self.metadatas = data["metadatas"]
            self.dimension = data["dimension"]
