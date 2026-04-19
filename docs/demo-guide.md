# Demo Guide

## Local API

From the repository root:

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload --port 8000
```

Useful endpoints:

- `GET /health`
- `GET /sources`
- `POST /questions`
- `GET /metrics`
- `GET /evals/latest`
- `POST /automation/n8n/events`

## Local Web App

From the repository root:

```bash
npm install
npm run dev:web
```

Open `http://localhost:3000`.

## Demo Script

1. Ask: `Why did enterprise SSO fail after domain verification?`
2. Show the fresh generated answer, citations, confidence, trace ID, and latency.
3. Ask a similar question: `Why is SAML login failing after verifying the domain?`
4. Show the semantic cache hit and lower latency.
5. Open the metric cards and explain cache hit rate, latency, and token savings.
6. Mention the eval endpoint and n8n workflow export as production operations layers.

## Docker Compose

```bash
docker compose up --build
```

To include n8n:

```bash
docker compose --profile automation up --build
```

