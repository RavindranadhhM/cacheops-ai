"use client";

import { ChangeEvent, FormEvent, useEffect, useMemo, useState } from "react";
import { supabase } from "@/lib/supabase";

type Citation = {
  chunk_id: string;
  title: string;
  source: string;
  source_type: string;
  updated_at: string;
  score: number;
  snippet: string;
};

type Answer = {
  trace_id: string;
  question: string;
  answer: string;
  mode: "cache" | "generated";
  confidence: number;
  latency_ms: number;
  saved_ms: number;
  token_estimate: number;
  citations: Citation[];
  policy_checks: string[];
};

type Metrics = {
  total_queries: number;
  cache_hits: number;
  cache_hit_rate: number;
  avg_latency_ms: number;
  avg_cached_latency_ms: number;
  avg_generated_latency_ms: number;
  estimated_tokens_saved: number;
  estimated_cost_saved_usd: number;
  low_confidence_rate: number;
};

type Source = {
  id: string;
  title: string;
  source: string;
  source_type: string;
  version: string;
  updated_at: string;
  tags: string[];
};

type IngestMode = "text" | "url" | "file";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const WORKSPACE_SLUG = "saas-support";

const sampleQuestions = [
  "Why did enterprise SSO fail after domain verification?",
  "Which webhook failures will retry automatically?",
  "How long are deleted workspaces recoverable?",
  "What should we do during a Sev-1 customer incident?",
];

const fallbackAnswer: Answer = {
  trace_id: "demo-local",
  question: sampleQuestions[0],
  answer:
    "The SSO failure is most likely caused by stale SAML metadata, DNS TXT propagation delay, a mismatched ACS URL, or an IdP certificate rotation. Verify the TXT record, refresh metadata, confirm ACS and Entity ID values, then retry.",
  mode: "generated",
  confidence: 0.91,
  latency_ms: 1180,
  saved_ms: 0,
  token_estimate: 668,
  citations: [
    {
      chunk_id: "sso-domain-verification",
      title: "Enterprise SSO Domain Verification Runbook",
      source: "support/runbooks/enterprise-sso.md",
      source_type: "Runbook",
      updated_at: "2026-04-12",
      score: 0.87,
      snippet:
        "Enterprise SSO setup can fail after domain verification when DNS TXT records have not propagated, the SAML metadata URL is stale, or the ACS URL does not match...",
    },
  ],
  policy_checks: ["demo mode", "citations attached", "answer ready"],
};

const fallbackMetrics: Metrics = {
  total_queries: 1,
  cache_hits: 0,
  cache_hit_rate: 0,
  avg_latency_ms: 1180,
  avg_cached_latency_ms: 42,
  avg_generated_latency_ms: 1180,
  estimated_tokens_saved: 0,
  estimated_cost_saved_usd: 0,
  low_confidence_rate: 0,
};

const fallbackSources: Source[] = [
  {
    id: "demo-sso",
    title: "Enterprise SSO Domain Verification Runbook",
    source: "support/runbooks/enterprise-sso.md",
    source_type: "Runbook",
    version: "demo",
    updated_at: "2026-04-19",
    tags: ["sso", "saml", "dns"],
  },
  {
    id: "demo-webhook",
    title: "Webhook Delivery Retry Behavior",
    source: "docs/integrations/webhooks.md",
    source_type: "Docs",
    version: "demo",
    updated_at: "2026-04-19",
    tags: ["webhook", "retry"],
  },
];

async function currentAccessToken(): Promise<string | null> {
  if (!supabase) return null;
  const {
    data: { session },
  } = await supabase.auth.getSession();
  return session?.access_token ?? null;
}

function requestHeaders(token?: string | null): HeadersInit {
  return token
    ? { Authorization: `Bearer ${token}` }
    : { "X-User-Email": "demo@cacheops.ai" };
}

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const token = await currentAccessToken();
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...requestHeaders(token),
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed for ${path}`);
  }
  return response.json();
}

export default function Home() {
  const [email, setEmail] = useState("");
  const [sessionEmail, setSessionEmail] = useState<string | null>(null);
  const [question, setQuestion] = useState(sampleQuestions[0]);
  const [answer, setAnswer] = useState<Answer>(fallbackAnswer);
  const [metrics, setMetrics] = useState<Metrics>(fallbackMetrics);
  const [sources, setSources] = useState<Source[]>(fallbackSources);
  const [history, setHistory] = useState<Answer[]>([fallbackAnswer]);
  const [loading, setLoading] = useState(false);
  const [ingestLoading, setIngestLoading] = useState(false);
  const [status, setStatus] = useState("Live mode ready. Ask a question or ingest a source.");
  const [ingestMode, setIngestMode] = useState<IngestMode>("text");
  const [textTitle, setTextTitle] = useState("Support note");
  const [textTags, setTextTags] = useState("manual, support");
  const [textContent, setTextContent] = useState(
    "Paste markdown, notes, or policy text here to ingest it into the workspace.",
  );
  const [urlValue, setUrlValue] = useState("");
  const [urlTags, setUrlTags] = useState("external, docs");
  const [fileTags, setFileTags] = useState("upload");
  const [fileValue, setFileValue] = useState<File | null>(null);

  useEffect(() => {
    if (!supabase) return;
    void supabase.auth.getSession().then(({ data }) => {
      setSessionEmail(data.session?.user.email ?? null);
    });
    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, session) => {
      setSessionEmail(session?.user.email ?? null);
    });
    return () => subscription.unsubscribe();
  }, []);

  useEffect(() => {
    void refreshDashboard();
  }, []);

  const metricCards = useMemo(
    () => [
      {
        label: "Cache hit rate",
        value: `${Math.round(metrics.cache_hit_rate * 100)}%`,
        detail: `${metrics.cache_hits}/${metrics.total_queries} queries`,
      },
      {
        label: "Cached latency",
        value: `${metrics.avg_cached_latency_ms} ms`,
        detail: "semantic reuse path",
      },
      {
        label: "Generated latency",
        value: `${metrics.avg_generated_latency_ms} ms`,
        detail: "retrieval plus generation",
      },
      {
        label: "Tokens saved",
        value: metrics.estimated_tokens_saved.toLocaleString(),
        detail: `$${metrics.estimated_cost_saved_usd.toFixed(4)} estimated`,
      },
    ],
    [metrics],
  );

  async function refreshDashboard() {
    try {
      const [nextMetrics, nextSources] = await Promise.all([
        fetchJson<Metrics>("/metrics"),
        fetchJson<Source[]>(`/sources?workspace_slug=${WORKSPACE_SLUG}`),
      ]);
      setMetrics(nextMetrics);
      setSources(nextSources);
      setStatus("Connected to live API. Sources and metrics are synced.");
    } catch {
      setSources(fallbackSources);
      setMetrics(fallbackMetrics);
      setStatus("API unavailable. Showing local demo data.");
    }
  }

  async function submit(nextQuestion = question) {
    const trimmed = nextQuestion.trim();
    if (!trimmed) return;
    setLoading(true);
    setStatus("Running retrieval, cache policy, and citation checks...");
    try {
      const nextAnswer = await fetchJson<Answer>("/questions", {
        method: "POST",
        body: JSON.stringify({ question: trimmed, workspace_slug: WORKSPACE_SLUG }),
      });
      setAnswer(nextAnswer);
      setHistory((items) => [nextAnswer, ...items].slice(0, 6));
      setMetrics(await fetchJson<Metrics>("/metrics"));
      setStatus("Answer complete. Trace stored with citations.");
    } catch {
      const demoAnswer = { ...fallbackAnswer, question: trimmed, trace_id: "offline-demo" };
      setAnswer(demoAnswer);
      setHistory((items) => [demoAnswer, ...items].slice(0, 6));
      setStatus("API unavailable. Showing local demo response.");
    } finally {
      setLoading(false);
    }
  }

  async function handleMagicLink(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!supabase || !email.trim()) return;
    const { error } = await supabase.auth.signInWithOtp({
      email: email.trim(),
      options: {
        emailRedirectTo: typeof window !== "undefined" ? window.location.href : undefined,
      },
    });
    setStatus(
      error ? `Sign-in failed: ${error.message}` : "Magic link sent. Check your inbox.",
    );
  }

  async function handleIngestSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIngestLoading(true);
    setStatus("Indexing source and syncing the knowledge space...");
    try {
      if (ingestMode === "text") {
        await fetchJson("/ingest/text", {
          method: "POST",
          body: JSON.stringify({
            title: textTitle,
            content: textContent,
            source_type: "Manual",
            workspace_slug: WORKSPACE_SLUG,
            tags: splitTags(textTags),
          }),
        });
      } else if (ingestMode === "url") {
        await fetchJson("/ingest/url", {
          method: "POST",
          body: JSON.stringify({
            url: urlValue,
            workspace_slug: WORKSPACE_SLUG,
            tags: splitTags(urlTags),
          }),
        });
      } else if (fileValue) {
        const token = await currentAccessToken();
        const body = new FormData();
        body.append("file", fileValue);
        body.append("workspace_slug", WORKSPACE_SLUG);
        body.append("tags", fileTags);
        const response = await fetch(`${API_URL}/ingest/file`, {
          method: "POST",
          headers: requestHeaders(token),
          body,
        });
        if (!response.ok) {
          throw new Error(await response.text());
        }
      }
      await refreshDashboard();
      setStatus("Source indexed successfully.");
      if (ingestMode === "file") {
        setFileValue(null);
      }
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unknown ingest error";
      setStatus(`Ingestion failed: ${message}`);
    } finally {
      setIngestLoading(false);
    }
  }

  function handleQuestionSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submit();
  }

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    setFileValue(event.target.files?.[0] ?? null);
  }

  return (
    <main className="min-h-screen bg-[#f5f7f4] text-[#101511]">
      <section className="border-b border-[#d7ddd4] bg-[#101511] text-white">
        <div className="mx-auto grid min-h-[92vh] max-w-7xl items-stretch gap-8 px-5 py-5 md:px-8 lg:grid-cols-[0.86fr_1.14fr]">
          <div className="flex min-h-[920px] flex-col justify-between lg:sticky lg:top-5 lg:h-[calc(100vh-40px)]">
            <nav className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-[#7ee0b1]">CacheOps AI</p>
                <h1 className="text-2xl font-semibold">AI Support Reliability Platform</h1>
              </div>
              <div className="min-w-28 rounded-md border border-white/15 px-3 py-2 text-center text-sm text-white/80">
                {answer.mode === "cache" ? "Cache hit" : "Fresh answer"}
              </div>
            </nav>

            <div className="py-10">
              <div className="mb-6 flex flex-wrap items-center gap-3">
                <span className="rounded-md border border-white/15 px-3 py-2 text-sm text-white/80">
                  {supabase
                    ? sessionEmail
                      ? `Signed in as ${sessionEmail}`
                      : "Supabase auth ready"
                    : "Demo auth mode"}
                </span>
                {supabase && !sessionEmail ? (
                  <form className="flex flex-wrap gap-2" onSubmit={handleMagicLink}>
                    <input
                      className="h-10 rounded-md border border-white/15 bg-white/10 px-3 text-sm text-white placeholder:text-white/40"
                      onChange={(event) => setEmail(event.target.value)}
                      placeholder="name@company.com"
                      value={email}
                    />
                    <button
                      className="h-10 rounded-md bg-white px-3 text-sm font-medium text-[#101511]"
                      type="submit"
                    >
                      Send magic link
                    </button>
                  </form>
                ) : null}
              </div>

              <p className="mb-4 text-sm uppercase tracking-[0.18em] text-[#7ee0b1]">
                RAG + semantic cache + evals + automation
              </p>
              <h2 className="max-w-3xl text-5xl font-semibold leading-tight md:text-6xl">
                Production-style AI support copilot with measurable reliability.
              </h2>
              <p className="mt-5 max-w-2xl text-lg leading-8 text-white/72">
                Ask operational questions across runbooks, policies, docs, and incident
                playbooks. Ingest new knowledge from notes, URLs, and files without
                leaving the product.
              </p>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              {metricCards.map((metric) => (
                <div className="rounded-lg border border-white/12 bg-white/[0.06] p-4" key={metric.label}>
                  <p className="text-sm text-white/60">{metric.label}</p>
                  <p className="mt-2 text-3xl font-semibold">{metric.value}</p>
                  <p className="mt-1 text-sm text-white/50">{metric.detail}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="flex flex-col gap-4 rounded-lg border border-white/12 bg-white p-4 text-[#101511] shadow-2xl shadow-black/30 md:p-5">
            <div className="flex min-h-20 flex-wrap items-center justify-between gap-3 border-b border-[#e2e7df] pb-4">
              <div>
                <p className="text-sm font-medium text-[#39705a]">Support Knowledge Space</p>
                <h3 className="text-2xl font-semibold">Ask, ingest, inspect</h3>
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  className="h-10 rounded-md border border-[#d5ddd2] px-3 text-sm font-medium text-[#334139] transition hover:border-[#2f8f62]"
                  onClick={() => void refreshDashboard()}
                  type="button"
                >
                  Refresh
                </button>
                <p className="min-h-10 max-w-sm rounded-md bg-[#e9f8ef] px-3 py-2 text-sm leading-5 text-[#24543f]">
                  {status}
                </p>
              </div>
            </div>

            <div className="grid gap-4 xl:grid-cols-[1.1fr_0.9fr]">
              <section className="grid gap-4">
                <form className="grid gap-3 rounded-lg border border-[#dfe6dc] bg-[#fbfcfa] p-4" onSubmit={handleQuestionSubmit}>
                  <div className="flex items-center justify-between">
                    <h4 className="font-semibold">Question Console</h4>
                    <span className="text-sm text-[#657166]">{sources.length} sources indexed</span>
                  </div>
                  <textarea
                    className="min-h-28 resize-none rounded-lg border border-[#ccd6ca] bg-white p-4 text-base outline-none transition focus:border-[#2f8f62] focus:ring-4 focus:ring-[#d8f4e4]"
                    onChange={(event) => setQuestion(event.target.value)}
                    value={question}
                  />
                  <div className="flex flex-wrap gap-2">
                    {sampleQuestions.map((sample) => (
                      <button
                        className="rounded-md border border-[#d5ddd2] px-3 py-2 text-sm text-[#334139] transition hover:border-[#2f8f62] hover:bg-[#eef8f1]"
                        key={sample}
                        onClick={() => {
                          setQuestion(sample);
                          void submit(sample);
                        }}
                        type="button"
                      >
                        {sample}
                      </button>
                    ))}
                  </div>
                  <button
                    className="h-12 rounded-md bg-[#1d7a4d] px-4 font-semibold text-white transition hover:bg-[#15643f] disabled:cursor-not-allowed disabled:bg-[#7d998a]"
                    disabled={loading}
                    type="submit"
                  >
                    {loading ? "Analyzing..." : "Ask CacheOps"}
                  </button>
                </form>

                <section className="min-h-56 rounded-lg border border-[#dfe6dc] bg-[#fbfcfa] p-4">
                  <div className="mb-3 flex flex-wrap items-center gap-2">
                    <span className="rounded-md bg-[#101511] px-2 py-1 text-xs font-semibold uppercase tracking-wide text-white">
                      {answer.mode}
                    </span>
                    <span className="text-sm text-[#5d6b61]">trace {answer.trace_id}</span>
                    <span className="text-sm text-[#5d6b61]">{answer.latency_ms} ms</span>
                    <span className="text-sm text-[#5d6b61]">
                      {Math.round(answer.confidence * 100)}% confidence
                    </span>
                  </div>
                  <p className="text-lg leading-8">{answer.answer}</p>
                </section>

                <div className="grid gap-4 lg:grid-cols-2">
                  <section>
                    <h4 className="mb-2 font-semibold">Citations</h4>
                    <div className="grid gap-2">
                      {answer.citations.map((citation) => (
                        <article className="rounded-lg border border-[#dfe6dc] p-3" key={citation.chunk_id}>
                          <div className="flex items-start justify-between gap-3">
                            <div>
                              <p className="font-medium">{citation.title}</p>
                              <p className="text-sm text-[#667268]">{citation.source}</p>
                            </div>
                            <span className="rounded-md bg-[#eef3eb] px-2 py-1 text-xs">
                              {citation.score}
                            </span>
                          </div>
                          <p className="mt-2 text-sm leading-6 text-[#4b5850]">{citation.snippet}</p>
                        </article>
                      ))}
                    </div>
                  </section>

                  <section>
                    <h4 className="mb-2 font-semibold">Reliability Checks</h4>
                    <div className="grid gap-2">
                      {answer.policy_checks.map((check) => (
                        <div className="rounded-lg border border-[#dfe6dc] bg-white px-3 py-2 text-sm" key={check}>
                          {check}
                        </div>
                      ))}
                    </div>
                    <h4 className="mb-2 mt-4 font-semibold">Recent Questions</h4>
                    <div className="grid gap-2">
                      {history.map((item) => (
                        <button
                          className="rounded-lg border border-[#dfe6dc] px-3 py-2 text-left text-sm transition hover:border-[#2f8f62]"
                          key={`${item.trace_id}-${item.question}`}
                          onClick={() => setAnswer(item)}
                          type="button"
                        >
                          <span className="font-medium">{item.mode}</span> · {item.question}
                        </button>
                      ))}
                    </div>
                  </section>
                </div>
              </section>

              <aside className="grid gap-4">
                <section className="rounded-lg border border-[#dfe6dc] bg-[#fbfcfa] p-4">
                  <div className="mb-3 flex items-center justify-between">
                    <h4 className="font-semibold">Ingestion Center</h4>
                    <div className="flex rounded-md border border-[#d5ddd2] p-1">
                      {(["text", "url", "file"] as IngestMode[]).map((mode) => (
                        <button
                          className={`rounded-md px-3 py-1.5 text-sm ${
                            ingestMode === mode ? "bg-[#1d7a4d] text-white" : "text-[#445048]"
                          }`}
                          key={mode}
                          onClick={() => setIngestMode(mode)}
                          type="button"
                        >
                          {mode}
                        </button>
                      ))}
                    </div>
                  </div>

                  <form className="grid gap-3" onSubmit={handleIngestSubmit}>
                    {ingestMode === "text" ? (
                      <>
                        <input
                          className="h-11 rounded-lg border border-[#ccd6ca] bg-white px-3 text-sm outline-none focus:border-[#2f8f62] focus:ring-4 focus:ring-[#d8f4e4]"
                          onChange={(event) => setTextTitle(event.target.value)}
                          placeholder="Document title"
                          value={textTitle}
                        />
                        <input
                          className="h-11 rounded-lg border border-[#ccd6ca] bg-white px-3 text-sm outline-none focus:border-[#2f8f62] focus:ring-4 focus:ring-[#d8f4e4]"
                          onChange={(event) => setTextTags(event.target.value)}
                          placeholder="tag1, tag2"
                          value={textTags}
                        />
                        <textarea
                          className="min-h-40 resize-none rounded-lg border border-[#ccd6ca] bg-white p-3 text-sm outline-none focus:border-[#2f8f62] focus:ring-4 focus:ring-[#d8f4e4]"
                          onChange={(event) => setTextContent(event.target.value)}
                          value={textContent}
                        />
                      </>
                    ) : null}

                    {ingestMode === "url" ? (
                      <>
                        <input
                          className="h-11 rounded-lg border border-[#ccd6ca] bg-white px-3 text-sm outline-none focus:border-[#2f8f62] focus:ring-4 focus:ring-[#d8f4e4]"
                          onChange={(event) => setUrlValue(event.target.value)}
                          placeholder="https://docs.example.com/article"
                          value={urlValue}
                        />
                        <input
                          className="h-11 rounded-lg border border-[#ccd6ca] bg-white px-3 text-sm outline-none focus:border-[#2f8f62] focus:ring-4 focus:ring-[#d8f4e4]"
                          onChange={(event) => setUrlTags(event.target.value)}
                          placeholder="external, docs"
                          value={urlTags}
                        />
                        <p className="text-sm leading-6 text-[#59665d]">
                          HTML is cleaned before chunking. Useful for public docs, changelogs, and guides.
                        </p>
                      </>
                    ) : null}

                    {ingestMode === "file" ? (
                      <>
                        <label className="grid gap-2 rounded-lg border border-dashed border-[#ccd6ca] bg-white p-4 text-sm text-[#445048]">
                          <span>{fileValue ? fileValue.name : "Choose markdown, text, or PDF"}</span>
                          <input
                            accept=".md,.txt,.pdf"
                            className="text-sm"
                            onChange={handleFileChange}
                            type="file"
                          />
                        </label>
                        <input
                          className="h-11 rounded-lg border border-[#ccd6ca] bg-white px-3 text-sm outline-none focus:border-[#2f8f62] focus:ring-4 focus:ring-[#d8f4e4]"
                          onChange={(event) => setFileTags(event.target.value)}
                          placeholder="upload, policy"
                          value={fileTags}
                        />
                      </>
                    ) : null}

                    <button
                      className="h-11 rounded-md bg-[#101511] px-4 font-semibold text-white transition hover:bg-[#1f2721] disabled:cursor-not-allowed disabled:bg-[#88938b]"
                      disabled={
                        ingestLoading ||
                        (ingestMode === "text" && (!textTitle.trim() || !textContent.trim())) ||
                        (ingestMode === "url" && !urlValue.trim()) ||
                        (ingestMode === "file" && !fileValue)
                      }
                      type="submit"
                    >
                      {ingestLoading ? "Indexing..." : "Ingest Source"}
                    </button>
                  </form>
                </section>

                <section className="rounded-lg border border-[#dfe6dc] bg-[#fbfcfa] p-4">
                  <div className="mb-3 flex items-center justify-between">
                    <h4 className="font-semibold">Indexed Sources</h4>
                    <span className="text-sm text-[#667268]">{sources.length} items</span>
                  </div>
                  <div className="grid max-h-[560px] gap-2 overflow-y-auto pr-1">
                    {sources.slice(0, 30).map((source) => (
                      <article className="rounded-lg border border-[#dfe6dc] bg-white p-3" key={source.id}>
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <p className="font-medium">{source.title}</p>
                            <p className="mt-1 text-sm text-[#667268]">{source.source}</p>
                          </div>
                          <span className="rounded-md bg-[#eef3eb] px-2 py-1 text-xs">
                            {source.source_type}
                          </span>
                        </div>
                        <div className="mt-3 flex flex-wrap gap-2">
                          {source.tags.slice(0, 4).map((tag) => (
                            <span
                              className="rounded-md border border-[#d5ddd2] px-2 py-1 text-xs text-[#59665d]"
                              key={`${source.id}-${tag}`}
                            >
                              {tag}
                            </span>
                          ))}
                        </div>
                      </article>
                    ))}
                  </div>
                </section>
              </aside>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto grid max-w-7xl gap-5 px-5 py-10 md:px-8 lg:grid-cols-3">
        {[
          [
            "Eval Studio",
            "Golden-question regression checks for groundedness, citation coverage, retrieval quality, and latency.",
          ],
          [
            "Source Operations",
            "Paste text, ingest public docs, or upload PDFs and markdown files directly into the workspace.",
          ],
          [
            "Production Signals",
            "Trace IDs, provider boundaries, Docker-backed infrastructure, source versioning, and cache invalidation.",
          ],
        ].map(([title, body]) => (
          <article className="rounded-lg border border-[#d7ddd4] bg-white p-5" key={title}>
            <h3 className="text-xl font-semibold">{title}</h3>
            <p className="mt-3 leading-7 text-[#526057]">{body}</p>
          </article>
        ))}
      </section>
    </main>
  );
}

function splitTags(value: string): string[] {
  return value
    .split(",")
    .map((tag) => tag.trim())
    .filter(Boolean);
}
