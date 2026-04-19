from __future__ import annotations

import json
from pathlib import Path

from app.services.ingestion import IngestionService


DATASET_ROOT = Path(__file__).resolve().parents[4] / "datasets" / "cacheops-cloud"


async def load_synthetic_dataset(ingestion: IngestionService) -> int:
    manifest_path = DATASET_ROOT / "manifest.json"
    if not manifest_path.exists():
        return 0
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    count = 0
    for source in manifest["sources"]:
        path = DATASET_ROOT / source["path"]
        if not path.exists():
            continue
        await ingestion.ingest_text(
            workspace_slug="saas-support",
            title=source["title"],
            content=path.read_text(encoding="utf-8"),
            source_type=source["source_type"],
            tags=source["tags"],
            uri=str(path.relative_to(DATASET_ROOT)),
        )
        count += 1
    return count

