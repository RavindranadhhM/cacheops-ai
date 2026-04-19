from __future__ import annotations

from app.data.demo_seed import DEMO_SOURCES
from app.services.ingestion import IngestionService


async def seed_demo_sources(ingestion: IngestionService) -> int:
    count = 0
    for source in DEMO_SOURCES:
        await ingestion.ingest_text(
            workspace_slug="saas-support",
            title=source["title"],
            content=source["content"],
            source_type=source["source_type"],
            tags=source["tags"],
            uri=source["uri"],
        )
        count += 1
    return count

