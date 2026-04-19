# Production Deployment

## Local Production Stack

Start Docker Desktop, then run:

```bash
docker compose up -d postgres redis qdrant
cd apps/api
.venv/bin/uvicorn app.main:app --reload --port 8000
```

Initialize data:

```bash
curl -X POST http://localhost:8000/admin/bootstrap
curl -X POST http://localhost:8000/admin/load-synthetic-dataset
```

Run the web app:

```bash
npm run dev:web
```

## Supabase

1. Create a Supabase project.
2. Open SQL Editor.
3. Run `infra/postgres/schema.sql`.
4. Set `DATABASE_URL` to the Supabase pooled Postgres connection string.

The schema is plain Postgres and avoids vendor-specific application logic, so it
can run locally or in Supabase.

## Qdrant Cloud

1. Create a Qdrant Cloud free cluster.
2. Set `QDRANT_URL`.
3. Set `QDRANT_API_KEY`.
4. Keep `QDRANT_COLLECTION=cacheops_chunks`.

The API creates the collection automatically if it does not exist.

## Redis

Use local Redis, Upstash, or any Redis-compatible provider.

Set:

```bash
REDIS_URL=...
```

Redis stores semantic cache metadata and falls back to process memory for local
demo mode.

## LLM And Embeddings

Free local mode:

```bash
LLM_PROVIDER=local
EMBEDDING_PROVIDER=local
```

Ollama mode:

```bash
LLM_PROVIDER=ollama
EMBEDDING_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_CHAT_MODEL=llama3.1
DEFAULT_EMBEDDING_MODEL=nomic-embed-text
```

## Render/Fly/Railway Style API Deployment

Ready-to-use files:

- Render: [render.yaml](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/render.yaml)
- Railway: [railway.json](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/railway.json)
- Fly.io: [fly.toml](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/fly.toml)
- Procfile: [apps/api/Procfile](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/apps/api/Procfile)
- API env template: [apps/api/.env.production.example](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/apps/api/.env.production.example)

Deploy `apps/api` as a Python web service:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Set environment variables for Postgres, Redis, Qdrant, and optional Ollama or
hosted provider settings.

## Vercel Web Deployment

Deploy `apps/web`.

Ready-to-use files:

- Vercel config: [apps/web/vercel.json](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/apps/web/vercel.json)
- Web env template: [apps/web/.env.production.example](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/apps/web/.env.production.example)

Set:

```bash
NEXT_PUBLIC_API_URL=https://your-api-domain.example.com
```

## Production Checklist

- Run schema against Postgres/Supabase
- Configure Redis
- Configure Qdrant
- Run `/admin/bootstrap`
- Run `/admin/load-synthetic-dataset`
- Verify `/health`
- Verify first generated answer
- Verify paraphrased cache hit
- Verify file ingestion
- Verify feedback recording

For the full cloud walkthrough, use [docs/cloud-checklist.md](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/docs/cloud-checklist.md).
