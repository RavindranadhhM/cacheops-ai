# Cloud Deployment Checklist

## Target Stack

- Database/Auth: Supabase
- Vector store: Qdrant Cloud
- Cache: Upstash Redis
- Web: Vercel
- API: Render, Railway, or Fly.io

## 1. Supabase

1. Create a project.
2. Enable email auth or magic links.
3. Run [infra/postgres/schema.sql](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/infra/postgres/schema.sql) in SQL Editor.
4. Copy:
   - project URL
   - anon key
   - Postgres connection string

## 2. Qdrant Cloud

1. Create a cluster.
2. Copy cluster URL.
3. Copy API key.
4. Keep collection name `cacheops_chunks`.

## 3. Upstash Redis

1. Create a Redis database.
2. Copy `REDIS_URL`.

## 4. API Host

Choose one:

- Render: use [render.yaml](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/render.yaml)
- Railway: use [railway.json](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/railway.json)
- Fly.io: use [fly.toml](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/fly.toml)

Set env vars from [apps/api/.env.production.example](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/apps/api/.env.production.example).

## 5. Web On Vercel

1. Import the repo or `apps/web`.
2. Set root directory to `apps/web` if using monorepo import.
3. Set environment variables from [apps/web/.env.production.example](/Users/ravindranadhm/Documents/Projects/RAG-Cache-based-project/apps/web/.env.production.example).
4. Deploy.

## 6. Post-Deploy Initialization

After the API is live:

```bash
curl -X POST https://YOUR-API-DOMAIN.example.com/admin/bootstrap
curl -X POST https://YOUR-API-DOMAIN.example.com/admin/load-synthetic-dataset
```

## 7. Smoke Tests

1. `/health` returns `database: true`, `qdrant: true`, `redis: true`
2. `/sources` returns loaded documents
3. First SSO question generates
4. SAML paraphrase hits cache after reset
5. URL ingestion works
6. File ingestion works
7. Supabase magic link login works

## 8. Demo-Ready Finish

1. Run `/admin/reset-cache`
2. Ask the SSO question
3. Ask the SAML paraphrase
4. Capture screenshots and a short demo video

