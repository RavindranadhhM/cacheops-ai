from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from io import BytesIO

import httpx
from bs4 import BeautifulSoup
from pypdf import PdfReader

from app.db.repository import Database, StoredChunk
from app.services.vector_index import VectorIndex


@dataclass(frozen=True)
class IngestionResult:
    source_id: str
    chunks: list[StoredChunk]


def chunk_text(text: str, max_words: int = 180, overlap: int = 35) -> list[str]:
    clean = re.sub(r"\s+", " ", text).strip()
    words = clean.split()
    if not words:
        return []
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = max(0, end - overlap)
    return chunks


def extract_pdf_text(data: bytes) -> str:
    reader = PdfReader(BytesIO(data))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_upload_text(filename: str, data: bytes) -> str:
    if filename.lower().endswith(".pdf"):
        return extract_pdf_text(data)
    return data.decode("utf-8", errors="ignore")


async def fetch_url_text(url: str) -> tuple[str, str]:
    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        response = await client.get(url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for item in soup(["script", "style", "nav", "footer"]):
        item.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else url
    text = soup.get_text(" ")
    return title, re.sub(r"\s+", " ", text).strip()


class IngestionService:
    def __init__(self, db: Database, vector_index: VectorIndex) -> None:
        self.db = db
        self.vector_index = vector_index

    async def ingest_text(
        self,
        workspace_slug: str,
        title: str,
        content: str,
        source_type: str,
        tags: list[str],
        uri: str | None = None,
    ) -> IngestionResult:
        self.db.init_schema()
        workspace_id = self.db.ensure_demo_workspace() if workspace_slug == "saas-support" else self.db.workspace_id(workspace_slug)
        if workspace_id is None:
            raise RuntimeError("Workspace is unavailable. Start Postgres or use demo fallback.")
        chunks = chunk_text(content)
        version = hashlib.sha256(content.encode()).hexdigest()[:12]
        source_uri = uri or f"manual://{hashlib.sha256(title.encode()).hexdigest()[:12]}"
        stored = self.db.upsert_source_with_chunks(
            workspace_id=workspace_id,
            title=title,
            uri=source_uri,
            source_type=source_type,
            version=version,
            tags=tags,
            chunks=chunks,
        )
        await self.vector_index.upsert(workspace_slug, stored)
        return IngestionResult(source_id=source_uri, chunks=stored)

    async def ingest_url(
        self, workspace_slug: str, url: str, tags: list[str]
    ) -> IngestionResult:
        title, content = await fetch_url_text(url)
        return await self.ingest_text(
            workspace_slug=workspace_slug,
            title=title,
            content=content,
            source_type="URL",
            tags=tags,
            uri=url,
        )

