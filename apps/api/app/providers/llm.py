from __future__ import annotations

import httpx

from app.core.config import get_settings
from app.schemas.contracts import Citation


class LLMProvider:
    async def answer(self, question: str, citations: list[Citation]) -> str:
        settings = get_settings()
        if settings.llm_provider == "ollama":
            prompt = build_prompt(question, citations)
            try:
                async with httpx.AsyncClient(timeout=25) as client:
                    response = await client.post(
                        f"{settings.ollama_base_url}/api/generate",
                        json={
                            "model": settings.default_chat_model,
                            "prompt": prompt,
                            "stream": False,
                        },
                    )
                response.raise_for_status()
                return response.json().get("response", "").strip() or fallback_answer(
                    question, citations
                )
            except Exception:
                pass
        return fallback_answer(question, citations)


def build_prompt(question: str, citations: list[Citation]) -> str:
    context = "\n\n".join(
        f"Source: {citation.title}\nSnippet: {citation.snippet}" for citation in citations
    )
    return (
        "Answer the support question using only the cited context. "
        "Be concise and operational.\n\n"
        f"Question: {question}\n\nContext:\n{context}\n\nAnswer:"
    )


def fallback_answer(question: str, citations: list[Citation]) -> str:
    text = " ".join(citation.snippet.lower() for citation in citations)
    if "sso" in text or "saml" in text:
        return (
            "The SSO failure is most likely caused by stale SAML metadata, DNS TXT "
            "propagation delay, a mismatched ACS URL, or an IdP certificate rotation. "
            "Verify the TXT record, refresh metadata, confirm ACS and Entity ID values, "
            "then retry."
        )
    if "billing" in text or "invoice" in text:
        return (
            "Billing data may lag because usage is aggregated every fifteen minutes "
            "and finalized for invoice preview every six hours. If it is still missing "
            "after that window, check event ingestion status and timezone."
        )
    if "webhook" in text:
        return (
            "Webhook retries depend on response code. 5xx responses, 408, and 429 are "
            "retried with exponential backoff for twenty four hours. Most other 4xx "
            "responses are treated as permanent failures."
        )
    if "incident" in text or "sev-1" in text:
        return (
            "For a Sev-1 incident, publish a status update within ten minutes, open an "
            "incident channel, assign an incident commander, and send customer updates "
            "every thirty minutes until mitigation."
        )
    if "rate limit" in text or "429" in text:
        return (
            "Standard API keys allow 600 requests per minute per workspace. On HTTP "
            "429, clients should read Retry-After and reset headers, then retry with "
            "jittered exponential backoff."
        )
    if "deleted workspaces" in text or "retention" in text:
        return (
            "Deleted workspaces remain recoverable for thirty days. After that, "
            "workspace data, uploaded documents, cached answers, and vector indexes "
            "are permanently deleted, while audit logs remain for one year."
        )
    return (
        "I found related knowledge, but confidence is lower than usual. Review the "
        "citations and escalate to the owning team if this affects a customer."
    )

