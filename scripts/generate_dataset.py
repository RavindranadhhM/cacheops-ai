from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "datasets" / "cacheops-cloud"
SOURCES = DATASET / "sources"
EVALS = DATASET / "evals"

DOMAINS = [
    ("sso", "Enterprise SSO", "identity", "SAML metadata, ACS URLs, certificates, and DNS verification"),
    ("scim", "SCIM Provisioning", "identity", "external IDs, bearer tokens, user sync, and attribute mapping"),
    ("billing", "Billing And Usage", "billing", "metering delay, invoice preview, plan changes, and credits"),
    ("webhooks", "Webhook Delivery", "integrations", "retry policy, signing secrets, event logs, and replay"),
    ("rate-limits", "API Rate Limits", "api", "HTTP 429, retry headers, quotas, and backoff"),
    ("incidents", "Incident Response", "operations", "Sev levels, status updates, commanders, and postmortems"),
    ("retention", "Data Retention", "security", "deletion windows, audit logs, legal hold, and recovery"),
    ("private-link", "Private Link", "networking", "endpoint approval, DNS, regions, and firewall rules"),
    ("migration", "Workspace Migration", "operations", "freeze windows, rollback plans, smoke tests, and secrets"),
    ("audit-logs", "Audit Logs", "security", "exports, checksums, events, and admin access"),
]

SCENARIOS = [
    "troubleshooting guide",
    "customer-facing FAQ",
    "internal escalation runbook",
    "release note",
    "known limitation",
    "security review note",
    "enterprise onboarding step",
    "support macro",
    "post-incident learning",
    "configuration checklist",
    "automation workflow note",
    "quality evaluation note",
]


def source_body(domain: tuple[str, str, str, str], scenario: str, index: int) -> str:
    slug, name, team, details = domain
    return (
        f"# {name} {scenario.title()}\n\n"
        f"Owner team: {team}.\n\n"
        f"This document covers {details}. The primary operational goal is to help "
        f"support agents answer customer questions quickly while preserving citation "
        f"quality and escalation context.\n\n"
        f"Common signals for this scenario include customer tier, workspace region, "
        f"recent configuration changes, request IDs, timestamps, and whether the issue "
        f"started after a release or migration.\n\n"
        f"Recommended action path {index}: verify the latest source version, collect "
        f"diagnostic evidence, check related automation events, confirm whether cached "
        f"answers are still fresh, and escalate to the owning team if confidence is low.\n\n"
        f"CacheOps should not answer from memory when the related source changed, when "
        f"feedback marked the prior answer incorrect, or when citations do not cover the "
        f"claim. The assistant should ask for clarification if the customer impact, "
        f"workspace, or integration type is ambiguous.\n"
    )


def main() -> None:
    SOURCES.mkdir(parents=True, exist_ok=True)
    EVALS.mkdir(parents=True, exist_ok=True)
    manifest = []
    evals = []
    counter = 1
    for domain in DOMAINS:
        slug, name, team, _ = domain
        for scenario in SCENARIOS:
            doc_slug = f"{slug}-{scenario.replace(' ', '-')}"
            path = SOURCES / f"{doc_slug}.md"
            path.write_text(source_body(domain, scenario, counter), encoding="utf-8")
            manifest.append(
                {
                    "title": f"{name} {scenario.title()}",
                    "path": str(path.relative_to(DATASET)),
                    "source_type": "Synthetic",
                    "tags": [slug, team, scenario.split()[0]],
                }
            )
            evals.append(
                {
                    "id": f"eval-{counter:03d}",
                    "question": f"What should support check for {name.lower()} during a {scenario}?",
                    "expected_sources": [str(path.relative_to(DATASET))],
                    "risk_level": "medium" if counter % 5 else "high",
                    "ideal_answer_notes": "Answer must cite the matching synthetic source and mention freshness checks.",
                }
            )
            counter += 1
    (DATASET / "manifest.json").write_text(
        json.dumps({"sources": manifest}, indent=2), encoding="utf-8"
    )
    (EVALS / "golden.json").write_text(json.dumps(evals, indent=2), encoding="utf-8")
    print(f"Generated {len(manifest)} sources and {len(evals)} eval cases.")


if __name__ == "__main__":
    main()

