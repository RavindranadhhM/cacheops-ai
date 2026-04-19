from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    allowed_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    database_url: str = "postgresql://postgres:postgres@localhost:5432/cacheops"
    redis_url: str = "redis://localhost:6379"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: Optional[str] = None
    qdrant_collection: str = "cacheops_chunks"
    embedding_provider: str = "local"
    llm_provider: str = "local"
    ollama_base_url: str = "http://localhost:11434"
    default_chat_model: str = "llama3.1"
    default_embedding_model: str = "nomic-embed-text"
    demo_workspace_slug: str = "saas-support"
    supabase_url: Optional[str] = None
    supabase_anon_key: Optional[str] = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
