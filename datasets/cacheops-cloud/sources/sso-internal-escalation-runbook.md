# Enterprise SSO Internal Escalation Runbook

Owner team: identity.

This document covers SAML metadata, ACS URLs, certificates, and DNS verification. The primary operational goal is to help support agents answer customer questions quickly while preserving citation quality and escalation context.

Common signals for this scenario include customer tier, workspace region, recent configuration changes, request IDs, timestamps, and whether the issue started after a release or migration.

Recommended action path 3: verify the latest source version, collect diagnostic evidence, check related automation events, confirm whether cached answers are still fresh, and escalate to the owning team if confidence is low.

CacheOps should not answer from memory when the related source changed, when feedback marked the prior answer incorrect, or when citations do not cover the claim. The assistant should ask for clarification if the customer impact, workspace, or integration type is ambiguous.
