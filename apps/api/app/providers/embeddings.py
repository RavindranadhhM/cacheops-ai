from __future__ import annotations

import hashlib
import math
import re
from collections import Counter

import httpx

from app.core.config import get_settings


TOKEN_RE = re.compile(r"[a-z0-9]+")
STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "what",
    "when",
    "why",
}


def tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.findall(text.lower()) if token not in STOPWORDS]


def sparse_vector(text: str) -> Counter[str]:
    return Counter(tokenize(text))


def cosine_sparse(left: Counter[str], right: Counter[str]) -> float:
    if not left or not right:
        return 0.0
    dot = sum(left[token] * right[token] for token in set(left) & set(right))
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    return dot / (left_norm * right_norm)


class EmbeddingProvider:
    dimensions = 384

    async def embed(self, text: str) -> list[float]:
        settings = get_settings()
        if settings.embedding_provider == "ollama":
            try:
                async with httpx.AsyncClient(timeout=8) as client:
                    response = await client.post(
                        f"{settings.ollama_base_url}/api/embeddings",
                        json={"model": settings.default_embedding_model, "prompt": text},
                    )
                response.raise_for_status()
                embedding = response.json()["embedding"]
                return normalize(embedding[: self.dimensions])
            except Exception:
                pass
        return local_embedding(text, self.dimensions)


def normalize(values: list[float]) -> list[float]:
    norm = math.sqrt(sum(value * value for value in values)) or 1.0
    return [value / norm for value in values]


def local_embedding(text: str, dimensions: int = 384) -> list[float]:
    vector = [0.0] * dimensions
    for token in tokenize(text):
        digest = hashlib.sha256(token.encode()).digest()
        index = int.from_bytes(digest[:4], "big") % dimensions
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign
    return normalize(vector)


def cosine_dense(left: list[float], right: list[float]) -> float:
    if not left or not right:
        return 0.0
    return sum(a * b for a, b in zip(left, right))

