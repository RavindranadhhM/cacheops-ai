# CacheOps AI

CacheOps AI is an industry-grade AI knowledge operations platform for support,
success, and engineering teams. It combines retrieval augmented generation,
semantic response caching, document ingestion, workflow automation, evaluation,
and observability into one production-style portfolio project.

## Product Thesis

Most RAG demos answer questions from PDFs. Real companies need more:

- fast answers with citations
- lower LLM cost through semantic caching
- reliable ingestion from changing knowledge sources
- quality evaluation before answers reach users
- dashboards for latency, cache hit rate, confidence, and cost savings
- automation around stale docs, failed answers, and weekly reporting

CacheOps AI is designed to demonstrate those production concerns end to end.

## Target Use Case

An internal AI support copilot for a SaaS company.

Support agents, customer success teams, and engineers can ask product, runbook,
incident, and policy questions across company knowledge sources. The system
returns cited answers, reuses semantically similar previous answers when safe,
and escalates low-confidence or stale-knowledge cases through automation.

## Core Capabilities

- Multi-source ingestion for PDFs, markdown, web pages, and manual knowledge
  entries
- Chunking, embedding, metadata extraction, and vector indexing
- Citation-grounded AI answers with source previews
- Semantic cache for similar questions and answer reuse
- Cache invalidation by source version, TTL, confidence, and embedding distance
- Latency, retrieval, cache, and quality dashboards
- Evaluation harness with golden questions and regression scoring
- n8n-compatible automation hooks for ingestion, alerts, and reports
- Dockerized local development with production-style environment separation
- API-first backend suitable for UI, automation, and future integrations

## Planned Stack

- Frontend: Next.js, TypeScript, Tailwind CSS, shadcn-style components
- Backend: FastAPI, Python, Pydantic, async workers
- Database: PostgreSQL through Supabase-compatible schema
- Vector store: Qdrant
- Cache: Redis-compatible semantic cache metadata and fast lookup layer
- LLM providers: local Ollama first, provider adapters for hosted APIs
- Automation: n8n webhook workflows
- Observability: structured logs, metrics, trace IDs, dashboard events
- Deployment: Docker Compose locally, cloud-ready service boundaries

## Repository Layout

```text
apps/
  web/                 Next.js user interface
  api/                 FastAPI backend
packages/
  shared/              Shared schemas, types, and contracts
automation/
  n8n/                 Workflow exports and webhook docs
docs/
  architecture.md      System design and data flow
  product-spec.md      Feature requirements and UX behavior
  resume-story.md      How to present the project in a portfolio
infra/
  docker/              Local infrastructure configuration
```

## Run Locally

API:

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload --port 8000
```

Web:

```bash
npm install
npm run dev:web
```

Open `http://localhost:3000`.

Full local stack:

```bash
docker compose up --build
```

Optional automation stack:

```bash
docker compose --profile automation up --build
```

## Production Upgrade Status

- Postgres/Supabase schema: implemented in `infra/postgres/schema.sql`
- Qdrant vector search: implemented with local fallback
- Redis semantic cache metadata: implemented with local fallback
- File/URL/text ingestion: implemented
- Synthetic dataset generator: implemented, currently 120 docs and 120 evals
- LLM/embedding adapters: local deterministic and Ollama-compatible adapters
- Auth/workspaces/feedback: implemented as header-based app scaffolding
- Deployment/case study/demo script: documented in `docs/`

## Deployment Files

- Vercel web config: [apps/web/vercel.json](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/apps/web/vercel.json)
- Render API config: [render.yaml](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/render.yaml)
- Railway API config: [railway.json](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/railway.json)
- Fly.io API config: [fly.toml](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/fly.toml)
- API production env template: [apps/api/.env.production.example](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/apps/api/.env.production.example)
- Web production env template: [apps/web/.env.production.example](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/apps/web/.env.production.example)
- Cloud checklist: [docs/cloud-checklist.md](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/docs/cloud-checklist.md)

## Portfolio Outcome

This project is intended to prove ability across:

- AI application architecture
- RAG systems and vector search
- low-latency caching strategy
- backend API design
- production UX
- automation and workflow integration
- observability and evaluation
- deployment-minded engineering
