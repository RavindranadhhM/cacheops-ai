from __future__ import annotations

import hashlib
from dataclasses import dataclass

from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, PointStruct, VectorParams

from app.core.config import get_settings
from app.db.repository import StoredChunk
from app.providers.embeddings import EmbeddingProvider, cosine_dense
from app.schemas.contracts import Citation


@dataclass(frozen=True)
class SearchResult:
    chunk: StoredChunk
    score: float


class VectorIndex:
    def __init__(self, embeddings: EmbeddingProvider) -> None:
        self.embeddings = embeddings
        self.settings = get_settings()
        self._client: QdrantClient | None = None

    def client(self) -> QdrantClient | None:
        if self._client is not None:
            return self._client
        try:
            client = QdrantClient(
                url=self.settings.qdrant_url,
                api_key=self.settings.qdrant_api_key,
                timeout=3,
            )
            client.get_collections()
            self._client = client
            return client
        except Exception:
            self._client = None
            return None

    def ensure_collection(self) -> bool:
        client = self.client()
        if client is None:
            return False
        try:
            names = [item.name for item in client.get_collections().collections]
            if self.settings.qdrant_collection not in names:
                client.create_collection(
                    collection_name=self.settings.qdrant_collection,
                    vectors_config=VectorParams(
                        size=self.embeddings.dimensions,
                        distance=Distance.COSINE,
                    ),
                )
            return True
        except Exception:
            self._client = None
            return False

    async def upsert(self, workspace_slug: str, chunks: list[StoredChunk]) -> bool:
        client = self.client()
        if client is None or not self.ensure_collection():
            return False
        points = []
        for chunk in chunks:
            vector = await self.embeddings.embed(chunk.content)
            point_id = int(hashlib.sha256(chunk.stable_id.encode()).hexdigest()[:16], 16)
            points.append(
                PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={
                        "workspace_slug": workspace_slug,
                        "stable_id": chunk.stable_id,
                        "title": chunk.title,
                        "source": chunk.source,
                        "source_type": chunk.source_type,
                        "version": chunk.version,
                        "updated_at": chunk.updated_at,
                        "content": chunk.content,
                        "tags": chunk.tags,
                    },
                )
            )
        client.upsert(collection_name=self.settings.qdrant_collection, points=points)
        return True

    async def search(
        self, workspace_slug: str, question: str, fallback_chunks: list[StoredChunk], limit: int = 4
    ) -> list[SearchResult]:
        query_vector = await self.embeddings.embed(question)
        client = self.client()
        if client is not None and self.ensure_collection():
            try:
                results = client.search(
                    collection_name=self.settings.qdrant_collection,
                    query_vector=query_vector,
                    query_filter={
                        "must": [
                            {"key": "workspace_slug", "match": {"value": workspace_slug}}
                        ]
                    },
                    limit=limit,
                )
                mapped = []
                for result in results:
                    payload = result.payload or {}
                    mapped.append(
                        SearchResult(
                            chunk=StoredChunk(
                                stable_id=str(payload["stable_id"]),
                                title=str(payload["title"]),
                                source=str(payload["source"]),
                                source_type=str(payload["source_type"]),
                                version=str(payload["version"]),
                                updated_at=str(payload["updated_at"]),
                                content=str(payload["content"]),
                                tags=list(payload.get("tags") or []),
                                metadata={},
                            ),
                            score=float(result.score),
                        )
                    )
                if mapped:
                    return mapped
            except Exception:
                pass
        scored = []
        for chunk in fallback_chunks:
            score = cosine_dense(query_vector, await self.embeddings.embed(chunk.content))
            scored.append(SearchResult(chunk=chunk, score=score))
        return sorted(scored, key=lambda item: item.score, reverse=True)[:limit]


def citation_from_result(result: SearchResult) -> Citation:
    chunk = result.chunk
    return Citation(
        chunk_id=chunk.stable_id,
        title=chunk.title,
        source=chunk.source,
        source_type=chunk.source_type,
        updated_at=chunk.updated_at,
        score=round(result.score, 3),
        snippet=chunk.content[:240] + ("..." if len(chunk.content) > 240 else ""),
    )
