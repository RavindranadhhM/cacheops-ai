# Product Spec

## Name

CacheOps AI

## One-Line Pitch

An AI knowledge operations platform that answers company support and engineering
questions with citations, semantic caching, evaluation, and automation.

## Primary Users

- Support agents who need fast, cited answers during customer conversations
- Customer success teams who need product and policy knowledge
- Engineering teams who need runbook and incident knowledge
- Support operations leads who care about quality, cost, and latency

## Main User Workflows

### 1. Create A Knowledge Space

A user creates a workspace for a product area, team, or customer-facing support
domain. Each space has documents, ingestion settings, evaluation questions, and
cache policies.

Expected behavior:

- create, rename, and archive spaces
- configure answer style and confidence thresholds
- view ingestion and query health per space

### 2. Ingest Knowledge

A user uploads or connects sources such as PDFs, markdown files, web pages,
runbooks, FAQs, changelogs, and policy documents.

Expected behavior:

- parse source text
- chunk content with stable chunk IDs
- compute embeddings
- index vectors with metadata
- record source version and ingestion status
- invalidate affected cache entries when a source changes

### 3. Ask A Question

A user asks a question inside a knowledge space.

Expected behavior:

- normalize and embed the question
- check semantic cache
- return a safe cached answer if similarity and freshness pass policy
- otherwise retrieve top source chunks
- generate a cited answer
- store answer, citations, latency, token estimate, confidence, and cache data

### 4. Inspect An Answer

A user can see why an answer was produced.

Expected behavior:

- show answer text
- show citations and source snippets
- show whether answer came from cache
- show retrieval score and confidence
- allow feedback: correct, incorrect, outdated, missing citation

### 5. Evaluate Quality

An operator runs evaluation sets before publishing a knowledge space or after
source updates.

Expected behavior:

- store golden questions
- compare answers across model/cache/retrieval settings
- score citation coverage, groundedness, latency, and cache behavior
- surface regressions

### 6. Automate Operations

n8n workflows can call ingestion and reporting endpoints.

Expected behavior:

- ingest new files from a watched source
- send weekly cache and quality report
- alert when low-confidence answer rate crosses threshold
- create review tasks for outdated or failed answers

## Differentiating Features

### Semantic Response Cache

The cache should avoid repeated LLM calls for semantically similar questions.

Policy inputs:

- question embedding similarity
- source version hash
- answer confidence
- citation availability
- time to live
- user feedback
- model and prompt version

Cached answers should never be used if related sources changed or if the prior
answer was flagged as incorrect.

### Cache Analytics

The dashboard should show:

- cache hit rate
- average cache lookup time
- average generated answer latency
- estimated tokens saved
- estimated cost saved
- stale cache invalidations
- top repeated question clusters

### Evaluation Harness

The project should include a small but realistic eval dataset for a fictional
SaaS product. This avoids depending on private data while still making the demo
feel real.

## Non-Functional Requirements

- p95 answer path should be designed around fast cache lookup before generation
- all API responses should include trace IDs
- ingestion should be asynchronous for larger documents
- every answer should be auditable through stored retrieval and citation data
- secrets must be environment-based, never committed
- local development should run through Docker Compose
- core business logic should be covered by unit tests
- API contracts should be documented

