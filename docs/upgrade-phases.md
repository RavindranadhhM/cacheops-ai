# Upgrade Phases

## Phase 1: Persistence

- Postgres/Supabase schema
- workspace, source, chunk, answer, citation, cache, feedback, and eval tables
- startup schema initialization for local development

## Phase 2: Real Retrieval

- Qdrant collection management
- chunk upserts with metadata payloads
- vector search with local fallback

## Phase 3: Semantic Cache

- Redis-backed cache entry index
- answer embeddings and source-version validation
- feedback-aware invalidation

## Phase 4: Ingestion

- manual text ingestion
- markdown/text/PDF upload
- URL ingestion with HTML cleanup
- chunking and indexing

## Phase 5: Dataset And Evals

- reproducible synthetic SaaS dataset generator
- 100+ support/ops/security/integration documents
- golden eval cases for retrieval and citation behavior

## Phase 6: Provider Adapters

- local deterministic embeddings for free demos
- Ollama embedding and chat fallback
- clean interfaces for hosted LLM providers

## Phase 7: Product Hardening

- auth-aware workspace headers
- feedback endpoint
- source freshness and cache invalidation
- deployment configuration

## Phase 8: Portfolio Packaging

- demo guide
- architecture docs
- case study
- resume bullets
- demo video script

