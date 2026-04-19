# Demo Video Script

## 0:00 - Product Setup

Introduce CacheOps AI as an AI support reliability platform for SaaS teams.
Emphasize that the project is about production AI systems, not a simple PDF
chatbot.

## 0:20 - Architecture

Show the architecture diagram and explain:

- FastAPI API
- Next.js UI
- Postgres/Supabase schema
- Qdrant vector search
- Redis semantic cache
- Ollama/local provider adapters
- n8n workflow hook

## 0:50 - Ask A Question

Ask:

`Why did enterprise SSO fail after domain verification?`

Point out:

- generated answer
- citations
- trace ID
- latency
- confidence
- reliability checks

## 1:30 - Show Semantic Cache

Ask:

`Why is SAML login failing after verifying domain?`

Point out:

- cache hit
- lower latency
- source version validation
- feedback-aware policy

## 2:00 - Ingestion

Show the ingestion endpoints or upload UI path. Explain that markdown, text,
PDF, and URLs are chunked, versioned, embedded, stored, and indexed.

## 2:30 - Dataset And Evaluation

Show the synthetic dataset:

- 120 generated SaaS docs
- 120 golden eval cases
- support, security, billing, identity, incident, networking, and API domains

## 3:00 - Production Story

Explain why this is useful:

- lower latency
- lower LLM cost
- better support consistency
- auditable citations
- measurable answer quality

## 3:30 - Resume Close

Close with the resume story:

Built a production-style AI support reliability platform with RAG, semantic
caching, Postgres/Supabase persistence, Qdrant retrieval, Redis cache metadata,
document ingestion, evaluation datasets, feedback loops, and automation hooks.

