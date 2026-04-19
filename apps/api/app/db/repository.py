from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row

from app.core.config import get_settings
from app.schemas.contracts import AnswerResponse, SourceResponse, WorkspaceResponse


SCHEMA_PATH = Path(__file__).resolve().parents[4] / "infra" / "postgres" / "schema.sql"


@dataclass(frozen=True)
class StoredChunk:
    stable_id: str
    title: str
    source: str
    source_type: str
    version: str
    updated_at: str
    content: str
    tags: list[str]
    metadata: dict[str, Any]


class Database:
    def __init__(self) -> None:
        self.settings = get_settings()

    def connect(self):
        return psycopg.connect(self.settings.database_url, row_factory=dict_row)

    def available(self) -> bool:
        try:
            with self.connect() as conn:
                conn.execute("SELECT 1")
            return True
        except Exception:
            return False

    def init_schema(self) -> bool:
        try:
            with self.connect() as conn:
                conn.execute(SCHEMA_PATH.read_text())
                conn.commit()
            return True
        except Exception:
            return False

    def ensure_demo_workspace(self) -> str | None:
        try:
            with self.connect() as conn:
                user = conn.execute(
                    """
                    INSERT INTO users (email, display_name)
                    VALUES ('demo@cacheops.ai', 'Demo Operator')
                    ON CONFLICT (email) DO UPDATE SET display_name = EXCLUDED.display_name
                    RETURNING id
                    """
                ).fetchone()
                workspace = conn.execute(
                    """
                    INSERT INTO workspaces (slug, name, owner_user_id)
                    VALUES (%s, 'SaaS Support Knowledge Space', %s)
                    ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name
                    RETURNING id
                    """,
                    (self.settings.demo_workspace_slug, user["id"]),
                ).fetchone()
                conn.execute(
                    """
                    INSERT INTO workspace_members (workspace_id, user_id, role)
                    VALUES (%s, %s, 'owner')
                    ON CONFLICT (workspace_id, user_id) DO NOTHING
                    """,
                    (workspace["id"], user["id"]),
                )
                conn.commit()
                return str(workspace["id"])
        except Exception:
            return None

    def workspace_id(self, slug: str) -> str | None:
        try:
            with self.connect() as conn:
                row = conn.execute(
                    "SELECT id FROM workspaces WHERE slug = %s",
                    (slug,),
                ).fetchone()
            return str(row["id"]) if row else None
        except Exception:
            return None

    def upsert_user(self, email: str, display_name: str | None = None) -> str | None:
        try:
            with self.connect() as conn:
                row = conn.execute(
                    """
                    INSERT INTO users (email, display_name)
                    VALUES (%s, %s)
                    ON CONFLICT (email) DO UPDATE
                    SET display_name = EXCLUDED.display_name
                    RETURNING id
                    """,
                    (email, display_name or email.split("@")[0]),
                ).fetchone()
                conn.commit()
            return str(row["id"])
        except Exception:
            return None

    def create_workspace(self, email: str, slug: str, name: str) -> WorkspaceResponse | None:
        user_id = self.upsert_user(email)
        if user_id is None:
            return None
        with self.connect() as conn:
            row = conn.execute(
                """
                INSERT INTO workspaces (slug, name, owner_user_id)
                VALUES (%s, %s, %s)
                ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name
                RETURNING id, slug, name
                """,
                (slug, name, user_id),
            ).fetchone()
            conn.execute(
                """
                INSERT INTO workspace_members (workspace_id, user_id, role)
                VALUES (%s, %s, 'owner')
                ON CONFLICT (workspace_id, user_id) DO UPDATE SET role = EXCLUDED.role
                """,
                (row["id"], user_id),
            )
            conn.commit()
        return WorkspaceResponse(
            id=str(row["id"]),
            slug=row["slug"],
            name=row["name"],
            role="owner",
        )

    def list_workspaces(self, email: str) -> list[WorkspaceResponse]:
        user_id = self.upsert_user(email)
        if user_id is None:
            return []
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT w.id, w.slug, w.name, wm.role
                FROM workspaces w
                JOIN workspace_members wm ON wm.workspace_id = w.id
                WHERE wm.user_id = %s
                ORDER BY w.created_at DESC
                """,
                (user_id,),
            ).fetchall()
        return [
            WorkspaceResponse(
                id=str(row["id"]),
                slug=row["slug"],
                name=row["name"],
                role=row["role"],
            )
            for row in rows
        ]

    def upsert_source_with_chunks(
        self,
        workspace_id: str,
        title: str,
        uri: str,
        source_type: str,
        version: str,
        tags: list[str],
        chunks: list[str],
    ) -> list[StoredChunk]:
        content_hash = hashlib.sha256("\n".join(chunks).encode()).hexdigest()
        stored: list[StoredChunk] = []
        with self.connect() as conn:
            source = conn.execute(
                """
                INSERT INTO sources
                  (workspace_id, title, uri, source_type, version, content_hash, tags)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
                RETURNING id
                """,
                (workspace_id, title, uri, source_type, version, content_hash, tags),
            ).fetchone()
            if not source:
                source = conn.execute(
                    """
                    SELECT id FROM sources
                    WHERE workspace_id = %s AND uri = %s
                    ORDER BY created_at DESC LIMIT 1
                    """,
                    (workspace_id, uri),
                ).fetchone()
            for index, content in enumerate(chunks):
                stable_id = hashlib.sha256(
                    f"{workspace_id}:{uri}:{version}:{index}".encode()
                ).hexdigest()[:24]
                chunk_hash = hashlib.sha256(content.encode()).hexdigest()
                conn.execute(
                    """
                    INSERT INTO chunks
                      (source_id, workspace_id, stable_id, ordinal, title, content,
                       content_hash, token_estimate, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (stable_id) DO UPDATE
                    SET content = EXCLUDED.content,
                        content_hash = EXCLUDED.content_hash,
                        token_estimate = EXCLUDED.token_estimate
                    """,
                    (
                        source["id"],
                        workspace_id,
                        stable_id,
                        index,
                        title,
                        content,
                        chunk_hash,
                        max(1, len(content.split())),
                        json.dumps({"tags": tags}),
                    ),
                )
                stored.append(
                    StoredChunk(
                        stable_id=stable_id,
                        title=title,
                        source=uri,
                        source_type=source_type,
                        version=version,
                        updated_at="now",
                        content=content,
                        tags=tags,
                        metadata={"tags": tags},
                    )
                )
            conn.commit()
        return stored

    def list_sources(self, workspace_slug: str) -> list[SourceResponse]:
        workspace_id = self.workspace_id(workspace_slug)
        if not workspace_id:
            return []
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, uri, source_type, version, updated_at, tags
                FROM sources
                WHERE workspace_id = %s
                ORDER BY updated_at DESC
                """,
                (workspace_id,),
            ).fetchall()
        return [
            SourceResponse(
                id=str(row["id"]),
                title=row["title"],
                source=row["uri"],
                source_type=row["source_type"],
                version=row["version"],
                updated_at=row["updated_at"].date().isoformat(),
                tags=list(row["tags"] or []),
            )
            for row in rows
        ]

    def list_chunks(self, workspace_slug: str) -> list[StoredChunk]:
        workspace_id = self.workspace_id(workspace_slug)
        if not workspace_id:
            return []
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT c.stable_id, c.title, c.content, c.metadata,
                       s.uri, s.source_type, s.version, s.updated_at, s.tags
                FROM chunks c
                JOIN sources s ON s.id = c.source_id
                WHERE c.workspace_id = %s
                ORDER BY s.updated_at DESC, c.ordinal ASC
                """,
                (workspace_id,),
            ).fetchall()
        return [
            StoredChunk(
                stable_id=row["stable_id"],
                title=row["title"],
                source=row["uri"],
                source_type=row["source_type"],
                version=row["version"],
                updated_at=row["updated_at"].date().isoformat(),
                content=row["content"],
                tags=list(row["tags"] or []),
                metadata=row["metadata"] or {},
            )
            for row in rows
        ]

    def record_answer(self, workspace_slug: str, response: AnswerResponse) -> None:
        workspace_id = self.workspace_id(workspace_slug)
        if not workspace_id:
            return
        with self.connect() as conn:
            question = conn.execute(
                """
                INSERT INTO questions
                  (workspace_id, trace_id, question, mode, latency_ms, confidence)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    workspace_id,
                    response.trace_id,
                    response.question,
                    response.mode,
                    response.latency_ms,
                    response.confidence,
                ),
            ).fetchone()
            answer = conn.execute(
                """
                INSERT INTO answers
                  (question_id, answer, token_estimate, saved_ms, policy_checks)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    question["id"],
                    response.answer,
                    response.token_estimate,
                    response.saved_ms,
                    response.policy_checks,
                ),
            ).fetchone()
            for citation in response.citations:
                conn.execute(
                    """
                    INSERT INTO citations
                      (answer_id, chunk_stable_id, title, source_uri, source_type,
                       score, snippet)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        answer["id"],
                        citation.chunk_id,
                        citation.title,
                        citation.source,
                        citation.source_type,
                        citation.score,
                        citation.snippet,
                    ),
                )
            conn.commit()

    def save_feedback(
        self, workspace_slug: str, trace_id: str, rating: str, note: str
    ) -> bool:
        workspace_id = self.workspace_id(workspace_slug)
        if not workspace_id:
            return False
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO feedback (workspace_id, trace_id, rating, note)
                VALUES (%s, %s, %s, %s)
                """,
                (workspace_id, trace_id, rating, note),
            )
            if rating in {"incorrect", "outdated"}:
                conn.execute(
                    """
                    UPDATE cache_entries
                    SET feedback_state = %s
                    WHERE workspace_id = %s AND answer_hash IN (
                      SELECT encode(sha256(a.answer::bytea), 'hex')
                      FROM questions q
                      JOIN answers a ON a.question_id = q.id
                      WHERE q.trace_id = %s
                    )
                    """,
                    (rating, workspace_id, trace_id),
                )
            conn.commit()
        return True
