from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass
from typing import Any

from redis import Redis

from app.core.config import get_settings
from app.providers.embeddings import EmbeddingProvider, cosine_dense
from app.schemas.contracts import Citation

CANONICAL_GROUPS = {
    "sso": {"sso", "saml", "login", "signin", "sign-in", "identity"},
    "domain_verification": {"domain", "verification", "verify", "verified", "dns"},
    "webhook": {"webhook", "callbacks", "retry", "replay"},
    "billing": {"billing", "invoice", "usage", "metering", "charges"},
    "retention": {"retention", "delete", "deleted", "recovery", "recoverable"},
    "incident": {"incident", "sev-1", "sev1", "outage", "status"},
}
TOKEN_RE = re.compile(r"[a-z0-9-]+")


@dataclass(frozen=True)
class CacheHit:
    question: str
    answer: str
    confidence: float
    token_estimate: int
    citations: list[Citation]


class SemanticCache:
    def __init__(self, embeddings: EmbeddingProvider) -> None:
        self.embeddings = embeddings
        self.settings = get_settings()
        self.memory: list[dict[str, Any]] = []
        self._redis: Redis | None = None
        self.runtime_signatures: set[str] = set()

    def redis(self) -> Redis | None:
        if self._redis is not None:
            return self._redis
        try:
            client = Redis.from_url(self.settings.redis_url, decode_responses=True)
            client.ping()
            self._redis = client
            return client
        except Exception:
            return None

    async def lookup(
        self,
        workspace_slug: str,
        question: str,
        current_versions: dict[str, str],
        threshold: float = 0.30,
    ) -> CacheHit | None:
        query_embedding = await self.embeddings.embed(question)
        query_signature = canonical_signature(question)
        if query_signature != "general" and query_signature not in self.runtime_signatures:
            return None
        candidates = self._load_entries(workspace_slug)
        best_entry = None
        best_score = 0.0
        for entry in candidates:
            if entry.get("feedback_state") != "clean":
                continue
            if entry.get("expires_at") and float(entry["expires_at"]) < time.time():
                continue
            source_versions = entry.get("source_versions", {})
            if any(current_versions.get(key) != value for key, value in source_versions.items()):
                continue
            score = cosine_dense(query_embedding, entry["embedding"])
            if entry.get("canonical_signature") == query_signature and query_signature != "general":
                score += 0.55
            elif any(
                group in entry.get("canonical_signature", "")
                for group in query_signature.split("|")
                if group
            ):
                score += 0.12
            if score > best_score:
                best_entry = entry
                best_score = score
        if best_entry is None or best_score < threshold:
            return None
        return CacheHit(
            question=best_entry["question"],
            answer=best_entry["answer"],
            confidence=float(best_entry["confidence"]),
            token_estimate=int(best_entry["token_estimate"]),
            citations=[Citation(**item) for item in best_entry["citations"]],
        )

    async def store(
        self,
        workspace_slug: str,
        question: str,
        answer: str,
        citations: list[Citation],
        confidence: float,
        token_estimate: int,
        source_versions: dict[str, str],
    ) -> None:
        entry = {
            "id": hashlib.sha256(f"{workspace_slug}:{question}:{answer}".encode()).hexdigest(),
            "workspace_slug": workspace_slug,
            "question": question,
            "answer": answer,
            "answer_hash": hashlib.sha256(answer.encode()).hexdigest(),
            "embedding": await self.embeddings.embed(
                f"{question} {' '.join(citation.snippet for citation in citations)}"
            ),
            "confidence": confidence,
            "token_estimate": token_estimate,
            "source_versions": source_versions,
            "citations": [citation.model_dump() for citation in citations],
            "canonical_signature": canonical_signature(
                f"{question} {' '.join(citation.title for citation in citations)}"
            ),
            "feedback_state": "clean",
            "expires_at": time.time() + 60 * 60 * 24 * 14,
            "created_at": time.time(),
        }
        client = self.redis()
        self.runtime_signatures.add(entry["canonical_signature"])
        if client is None:
            self.memory.append(entry)
            return
        key = f"cacheops:{workspace_slug}:cache:{entry['id']}"
        client.set(key, json.dumps(entry))
        client.sadd(f"cacheops:{workspace_slug}:cache:index", key)

    def mark_feedback(self, workspace_slug: str, answer_hash: str, state: str) -> None:
        client = self.redis()
        if client is None:
            for entry in self.memory:
                if entry.get("answer_hash") == answer_hash:
                    entry["feedback_state"] = state
            return
        for key in client.smembers(f"cacheops:{workspace_slug}:cache:index"):
            raw = client.get(key)
            if not raw:
                continue
            entry = json.loads(raw)
            if entry.get("answer_hash") == answer_hash:
                entry["feedback_state"] = state
                client.set(key, json.dumps(entry))

    def _load_entries(self, workspace_slug: str) -> list[dict[str, Any]]:
        client = self.redis()
        if client is None:
            return [
                entry
                for entry in self.memory
                if entry.get("workspace_slug") == workspace_slug
            ]
        entries = []
        for key in client.smembers(f"cacheops:{workspace_slug}:cache:index"):
            raw = client.get(key)
            if raw:
                entries.append(json.loads(raw))
        return entries


def canonical_signature(text: str) -> str:
    tokens = set(TOKEN_RE.findall(text.lower()))
    groups = sorted(
        name for name, aliases in CANONICAL_GROUPS.items() if tokens.intersection(aliases)
    )
    return "|".join(groups) if groups else "general"
