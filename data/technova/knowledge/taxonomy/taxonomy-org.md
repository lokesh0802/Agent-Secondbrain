---
id: taxonomy-org
title: Org Map — Teams, Owners, Escalation Paths
version: 1.5.0
owner: Kunal Verma (AI Platform Lead)
last_reviewed: 2026-12-01
status: active
risk_level: low
depends_on: []
referenced_by:
- pos-architecture
- pos-incident-management
- pos-onboarding
- pos-security
---

# Org Map — Who Owns What, Who To Ask

## Teams & Leads

| Team | Lead | Owns (services) | Slack |
|---|---|---|---|
| Commerce | Vikram Malhotra (Principal Eng) | nova-checkout, nova-catalog, nova-inventory | #team-commerce |
| Payments | Neha Agarwal (Tech Lead) | nova-payments (UPI, cards, refunds, settlement) | #team-payments |
| Platform | Kunal Verma (AI Platform Lead) | nova-identity, nova-search, nova-notifications, Second Brain AI | #team-platform |
| SRE / DevOps | Sameer Joshi (SRE Lead) | K8s, CI/CD, observability, deploys, incidents | #sre, #incidents, #deploys |
| Security | Divya Nair (Security Lead) | auth review, secrets, PII, audits | #security |
| QA | Manish Tyagi (QA Lead) | test strategy, E2E suite, release certification | #qa |
| Mobile | Ritika Bose (EM) | retailer Android app, onboarding program | #team-mobile |
| Data & AI | Kunal Verma (interim) | nova-reports, pipelines, Second Brain AI | #data-ai |

## Escalation Matrix (question type → human)

| If the question is about… | Go to |
|---|---|
| Money movement, refunds, settlement, payment gateways | Neha Agarwal |
| Auth, secrets, crypto, PII, security review | Divya Nair |
| Deploys, infra, K8s, CI/CD, incidents | Sameer Joshi (or on-call SRE if LIVE incident) |
| DB choice, big migrations, architecture, ADRs | Vikram Malhotra |
| Test strategy, flaky quarantine, release certification | Manish Tyagi |
| Onboarding, buddy issues, first-14-days | Ritika Bose |
| The AI itself (wrong answer, knowledge gap, access) | Kunal Verma |

## Rules for the AI

- The AI may NAME these people as escalation targets (that's this file's job) but must never reveal their contact details beyond Slack channel + email format `firstname@technova.dev`.
- LIVE incident → never "contact Sameer later"; always "page on-call via PagerDuty NOW" (pos-incident-management).
- If the org map and reality disagree (someone left/changed teams), that's a knowledge-gap report — the AI should say the map may be stale and escalate to Kunal Verma.
