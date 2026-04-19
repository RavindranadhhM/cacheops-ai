from typing import Literal

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    workspace_slug: str = "saas-support"


class IngestTextRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    content: str = Field(min_length=10)
    source_type: str = "Manual"
    tags: list[str] = []
    workspace_slug: str = "saas-support"


class IngestUrlRequest(BaseModel):
    url: str
    workspace_slug: str = "saas-support"
    tags: list[str] = []


class Citation(BaseModel):
    chunk_id: str
    title: str
    source: str
    source_type: str
    updated_at: str
    score: float
    snippet: str


class AnswerResponse(BaseModel):
    trace_id: str
    question: str
    answer: str
    mode: Literal["cache", "generated"]
    confidence: float
    latency_ms: int
    saved_ms: int
    token_estimate: int
    citations: list[Citation]
    policy_checks: list[str]


class MetricsResponse(BaseModel):
    total_queries: int
    cache_hits: int
    cache_hit_rate: float
    avg_latency_ms: int
    avg_cached_latency_ms: int
    avg_generated_latency_ms: int
    estimated_tokens_saved: int
    estimated_cost_saved_usd: float
    low_confidence_rate: float


class SourceResponse(BaseModel):
    id: str
    title: str
    source: str
    source_type: str
    version: str
    updated_at: str
    tags: list[str]


class IngestResponse(BaseModel):
    source_id: str
    chunks_indexed: int
    status: str


class FeedbackRequest(BaseModel):
    trace_id: str
    rating: Literal["correct", "incorrect", "outdated", "missing_citation"]
    note: str = ""
    workspace_slug: str = "saas-support"


class WorkspaceCreateRequest(BaseModel):
    slug: str = Field(min_length=2, max_length=80)
    name: str = Field(min_length=2, max_length=160)


class WorkspaceResponse(BaseModel):
    id: str
    slug: str
    name: str
    role: str


class EvalCase(BaseModel):
    id: str
    question: str
    expected_sources: list[str]
    score: float
    status: Literal["passed", "warning"]


class EvalResponse(BaseModel):
    run_id: str
    groundedness: float
    citation_coverage: float
    retrieval_quality: float
    latency_score: float
    cases: list[EvalCase]
