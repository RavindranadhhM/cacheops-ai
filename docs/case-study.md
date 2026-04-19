# CacheOps AI Case Study

## Problem

Support teams using AI assistants need fast answers, but speed alone is not
enough. Answers must be cited, fresh, auditable, and measurable. Repeated
questions should not call an LLM every time if a prior answer is still safe.

## Solution

CacheOps AI is an AI support reliability platform that combines RAG, semantic
response caching, evaluation, feedback, and automation. It is designed around a
fictional SaaS support organization so the public demo can be realistic without
using private data.

## Architecture

- FastAPI backend
- Next.js frontend
- Postgres/Supabase-compatible schema
- Qdrant vector search
- Redis semantic cache metadata
- Ollama-compatible LLM and embedding adapters
- n8n workflow hook

## Demo Narrative

1. Ask a support question about SSO failure.
2. Show the generated answer with citations and trace ID.
3. Ask a paraphrased SAML question.
4. Show semantic cache reuse and lower latency.
5. Upload or ingest a new source.
6. Show source indexing and future retrieval.
7. Record feedback and explain cache invalidation.
8. Show metrics and eval output.

## Engineering Highlights

- Source-version-aware semantic cache
- Fallback-first architecture for free local development
- Production schema for answers, citations, cache entries, feedback, and evals
- Reproducible synthetic dataset generation
- Provider boundaries for local and hosted models

