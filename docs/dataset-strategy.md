# Dataset Strategy

The current app uses a compact fictional SaaS support dataset so the product can
be demonstrated without private data or paid services. For a deployed portfolio
version, the dataset should become much broader while still staying legally safe.

## Dataset Goals

- Cover many enterprise support scenarios
- Include enough variety for meaningful retrieval and evaluation
- Avoid copyrighted/private company data
- Preserve citations and source metadata
- Support cache, freshness, and regression demos

## Recommended Dataset Mix

### 1. Synthetic SaaS Company Knowledge

Create a realistic fictional product called CacheOps Cloud with:

- product docs
- API docs
- integration guides
- onboarding guides
- billing policies
- security policies
- incident runbooks
- troubleshooting articles
- changelogs
- release notes
- customer-facing FAQs

This is the safest and best dataset for the main public demo because it avoids
license and privacy issues while letting us design the exact scenarios we need.

### 2. Public Open Documentation

Add optional connectors for permissively available public docs:

- Kubernetes docs
- PostgreSQL docs
- Python docs
- FastAPI docs
- n8n docs
- Supabase docs
- Qdrant docs

These should be ingested with source URLs, license notes, and update timestamps.

### 3. Synthetic Support Tickets

Generate support-ticket style data for:

- SSO setup failures
- API rate limits
- webhook retries
- billing disputes
- data deletion requests
- incident communications
- integration failures
- migration blockers

Each ticket should include issue, customer tier, severity, resolution, linked
knowledge source, and whether the answer was correct.

### 4. Golden Evaluation Set

Create 100 to 300 evaluation questions across:

- direct lookup questions
- multi-hop questions
- ambiguous questions
- outdated-source questions
- no-answer questions
- cache-hit paraphrases
- citation-required questions

Each eval case should include expected source IDs, ideal answer notes, risk
level, and pass/fail criteria.

## Dataset Milestones

### Demo Dataset

50 to 100 documents and 100 eval questions. Good for portfolio recording and
basic deployment.

### Strong Dataset

300 to 500 documents and 300 eval questions. Good enough to show retrieval
quality, cache clustering, and analytics.

### Advanced Dataset

1,000+ documents, 1,000+ synthetic tickets, and 500 eval questions. This makes
the project feel closer to a real internal support platform.

## Implementation Plan

- Store seed documents in `datasets/cacheops-cloud/sources`
- Store eval cases in `datasets/cacheops-cloud/evals`
- Add a loader script that ingests local markdown and JSON files
- Track source IDs, versions, tags, and update dates
- Add dataset generation scripts for synthetic tickets and paraphrases
- Keep all generated data reproducible with fixed seeds

