# Resume And Portfolio Story

## Resume Bullet Options

- Built CacheOps AI, a production-style RAG knowledge operations platform with
  semantic response caching, cited answers, document ingestion, evaluation, and
  automation workflows.
- Designed a semantic cache layer that reuses high-confidence answers for
  similar questions while invalidating stale entries when source documents
  change.
- Implemented observability dashboards for cache hit rate, p95 latency,
  retrieval quality, low-confidence answers, and estimated token cost savings.
- Created an evaluation harness for regression testing answer groundedness,
  citation coverage, retrieval quality, and latency across model configurations.
- Integrated n8n-compatible automation hooks for scheduled ingestion, stale
  knowledge alerts, and weekly AI operations reporting.

## Interview Talking Points

### Why This Project Exists

Most AI chatbot demos stop at retrieval and generation. Real AI products need
latency control, cost control, evaluation, observability, and source freshness.
CacheOps AI focuses on those production requirements.

### Most Interesting Technical Decision

The answer cache is semantic, not exact-match. That means the system can reuse
answers across differently worded questions, but only if policy checks pass:
embedding similarity, citation availability, confidence, source version, prompt
version, and feedback state.

### What Makes It Realistic

The project models an internal support copilot for a SaaS company. It includes
document lifecycle, answer auditing, quality evaluation, and operational
automation instead of only a chat interface.

### Demo Flow

1. Upload or seed product support documents.
2. Ask a question and show a fresh cited answer.
3. Ask a semantically similar question and show a cache hit.
4. Open analytics to show latency and cost savings.
5. Change a source document and show cache invalidation.
6. Run evaluation cases and show quality metrics.
7. Trigger or display an n8n workflow for weekly reporting or stale answer
   alerts.

