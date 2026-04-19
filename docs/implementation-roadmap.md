# Implementation Roadmap

## Phase 1: Product Foundation

- Build the dashboard shell
- Add API configuration, structured logging, and trace IDs
- Define database schema and migrations
- Add provider interfaces for embeddings, LLMs, vector store, and cache

## Phase 2: Ingestion

- Upload and parse markdown, text, and PDF files
- Chunk documents with source-version metadata
- Generate embeddings
- Upsert vectors into Qdrant
- Track ingestion jobs and failures

## Phase 3: Answering

- Implement question endpoint
- Retrieve relevant chunks
- Generate cited answers
- Store answer, citation, latency, and confidence records
- Stream responses to the UI

## Phase 4: Semantic Cache

- Store answer embeddings and cache policy metadata
- Lookup similar prior questions
- Validate source versions and confidence
- Return cache hits when safe
- Invalidate cache entries after source changes

## Phase 5: Evaluation And Analytics

- Add golden question eval sets
- Score groundedness, citation coverage, and retrieval quality
- Build latency, cost, cache, and confidence dashboards
- Add feedback loops for incorrect or outdated answers

## Phase 6: Automation

- Add signed webhook endpoints
- Export n8n workflows for ingestion and reports
- Alert on low-confidence answer spikes
- Create stale-source review automation

## Phase 7: Production Polish

- Dockerize web and API services
- Add CI checks
- Add tests for cache policy and ingestion
- Add seed demo dataset
- Record demo video and write case study

