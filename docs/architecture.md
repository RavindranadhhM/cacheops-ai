# Architecture

## System Overview

CacheOps AI is split into independent product surfaces:

- Web app for users and operators
- API service for ingestion, chat, evaluation, and analytics
- Worker process for parsing, chunking, embedding, and indexing
- PostgreSQL database for relational product state
- Qdrant vector store for semantic retrieval
- Redis-compatible cache for fast semantic cache metadata and hot data
- n8n workflows for automation and operational triggers

## Request Flow: Ask Question

```mermaid
sequenceDiagram
  participant User
  participant Web
  participant API
  participant Cache
  participant Vector
  participant LLM
  participant DB

  User->>Web: Ask question
  Web->>API: POST /questions
  API->>API: Normalize question
  API->>API: Embed question
  API->>Cache: Check semantic cache candidates
  Cache-->>API: Candidate answers
  API->>DB: Validate source versions and policy
  alt Cache hit
    API->>DB: Record query event
    API-->>Web: Cached cited answer
  else Cache miss
    API->>Vector: Retrieve source chunks
    Vector-->>API: Relevant chunks
    API->>LLM: Generate grounded answer
    LLM-->>API: Answer
    API->>DB: Store answer, citations, metrics
    API->>Cache: Store cache candidate
    API-->>Web: Fresh cited answer
  end
```

## Request Flow: Ingestion

```mermaid
sequenceDiagram
  participant User
  participant Web
  participant API
  participant Worker
  participant DB
  participant Vector
  participant Cache

  User->>Web: Upload source
  Web->>API: POST /sources
  API->>DB: Create source and ingestion job
  API-->>Web: Job accepted
  Worker->>DB: Claim ingestion job
  Worker->>Worker: Parse and chunk content
  Worker->>Worker: Generate embeddings
  Worker->>Vector: Upsert chunks
  Worker->>DB: Mark source version active
  Worker->>Cache: Invalidate affected entries
```

## Data Model

Core entities:

- `workspace`
- `source`
- `source_version`
- `chunk`
- `question`
- `answer`
- `citation`
- `cache_entry`
- `feedback`
- `eval_set`
- `eval_case`
- `eval_run`
- `automation_event`

## Latency Strategy

The lowest-latency path is:

1. normalize question
2. compute embedding
3. find candidate cache entries
4. validate freshness and confidence
5. return cached cited answer

The generated-answer path is slower, but should still optimize:

- parallel retrieval and metadata lookup where safe
- small top-k retrieval with reranking only when needed
- streaming answer output
- model/provider adapter abstraction
- source chunk deduplication before generation

## Production Concerns

- Trace ID on every API request
- Structured JSON logging
- Environment-based configuration
- Explicit provider adapters for LLM, embeddings, vector store, and cache
- Background worker for ingestion
- Versioned prompts and model settings
- Cache invalidation tied to source versions
- Tests around cache policy, retrieval contracts, and ingestion logic

