"""ChromaDB-backed tactical memory.

The embedding function is intentionally local and deterministic. It is not as
semantic as a neural embedding model, but it avoids downloads and paid APIs for
the MVP while preserving the same ChromaDB interface.
"""

from __future__ import annotations

import hashlib
import math
import re
import uuid
from typing import Any

from app.config import settings


COLLECTION_NAME = "tactical_notes"


class SimpleHashEmbeddingFunction:
    """Small deterministic embedding function compatible with current Chroma APIs."""

    def __call__(self, input: list[str]) -> list[list[float]]:  # noqa: A002 - Chroma expects this name.
        return [self._embed(text) for text in input]

    def embed_documents(self, input: list[str]) -> list[list[float]]:
        return self(input)

    def embed_query(self, input: str | list[str]) -> list[float] | list[list[float]]:
        if isinstance(input, str):
            return self._embed(input)
        return self(input)

    @staticmethod
    def name() -> str:
        return "br-scout-simple-hash"

    def get_config(self) -> dict[str, Any]:
        return {"dimensions": 64, "tokenizer": "unicode-word-hash"}

    @staticmethod
    def build_from_config(config: dict[str, Any]) -> "SimpleHashEmbeddingFunction":
        _ = config
        return SimpleHashEmbeddingFunction()

    def _embed(self, text: str, dimensions: int = 64) -> list[float]:
        vector = [0.0] * dimensions
        tokens = re.findall(r"[\wÀ-ÿ]+", text.lower())
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:2], "big") % dimensions
            sign = 1.0 if digest[2] % 2 == 0 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


def _get_collection() -> Any | None:
    try:
        import chromadb
    except Exception:
        return None

    settings.chroma_path.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(settings.chroma_path))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=SimpleHashEmbeddingFunction(),
        metadata={"description": "Memória tática local do BR Scout AI"},
    )


def add_tactical_note(team: str, text: str) -> str:
    collection = _get_collection()
    note_id = f"{team.lower().replace(' ', '-')}-{uuid.uuid4().hex[:12]}"
    if collection is None:
        return f"memory-unavailable:{note_id}"

    try:
        collection.add(
            ids=[note_id],
            documents=[text],
            metadatas=[{"team": team}],
        )
    except Exception:
        return f"memory-unavailable:{note_id}"
    return note_id


def search_tactical_memory(query: str, n_results: int = 5) -> list[dict[str, Any]]:
    collection = _get_collection()
    if collection is None:
        return []

    try:
        result = collection.query(query_texts=[query], n_results=n_results)
    except Exception:
        return []
    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0] if result.get("distances") else [None] * len(documents)

    return [
        {
            "text": document,
            "metadata": metadata,
            "distance": distance,
        }
        for document, metadata, distance in zip(documents, metadatas, distances)
    ]


def get_relevant_context(
    team: str | None = None,
    opponent: str | None = None,
    user_question: str | None = None,
    n_results: int = 5,
) -> str:
    query_parts = [part for part in (team, opponent, user_question) if part]
    if not query_parts:
        return ""

    notes = search_tactical_memory(" ".join(query_parts), n_results=n_results)
    if not notes:
        return ""

    lines = []
    for index, note in enumerate(notes, start=1):
        metadata = note.get("metadata") or {}
        lines.append(f"[Memória {index} | time={metadata.get('team', 'n/a')}] {note['text']}")
    return "\n".join(lines)
