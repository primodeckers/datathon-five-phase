import hashlib
import json
from pathlib import Path

import faiss
import numpy as np

from app.chunks import OVERLAP, SIZE, Chunk, split
from app.embeddings import MODEL, REV, Encoder, checksum
from app.manual import pages
from app.retrieval import rerank, search_text
from app.source import FILENAME


def manifest(chunks: list[Chunk], vectors: Path):
    return {
        "manual_id": chunks[0].manual_id,
        "encoder": MODEL,
        "revision": REV,
        "size": SIZE,
        "overlap": OVERLAP,
        "vectors_sha256": checksum(vectors),
        "chunks": {c.trecho_id: hashlib.sha256(c.text.encode()).hexdigest() for c in chunks},
    }


def build(directory: Path, encoder: Encoder, path: Path | None = None):
    chunks = split(pages(path or directory / FILENAME, official=path is None))
    vectors = directory / "manual.npy"
    # Limitar o uso de memória durante a codificação do guia completo.
    batches = [
        encoder.encode([c.text for c in chunks[start : start + 8]], query=False)
        for start in range(0, len(chunks), 8)
    ]
    np.save(vectors, np.concatenate(batches), allow_pickle=False)
    (directory / "index.json").write_text(
        json.dumps(manifest(chunks, vectors), indent=2), encoding="utf8"
    )


class Index:
    def __init__(self, directory: Path, encoder: Encoder, path: Path | None = None):
        self.encoder = encoder
        self.chunks = split(pages(path or directory / FILENAME, official=path is None))
        self.manual_id = self.chunks[0].manual_id
        vectors = directory / "manual.npy"
        if json.loads((directory / "index.json").read_bytes()) != manifest(self.chunks, vectors):
            raise ValueError("Índice incompatível com o manual ou o encoder")
        matrix = np.load(vectors, allow_pickle=False)
        if matrix.shape != (len(self.chunks), 384) or not np.allclose(
            np.linalg.norm(matrix, axis=1), 1, atol=1e-5
        ):
            raise ValueError("Vetores inválidos")
        self.db = faiss.IndexFlatIP(384)
        self.db.add(matrix)

    def search(self, text: str) -> list[tuple[Chunk, float]]:
        scores, indices = self.db.search(self.encoder.encode([search_text(text)], query=True), 10)
        hits = [
            (self.chunks[i], float(score))
            for i, score in zip(indices[0], scores[0], strict=True)
            if i >= 0
        ]
        return rerank(text, hits)
