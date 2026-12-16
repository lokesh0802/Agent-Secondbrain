---
id: taxonomy-glossary
title: TechNova Glossary & Internal Jargon
version: 1.8.0
owner: Kunal Verma (AI Platform Lead)
last_reviewed: 2026-11-28
status: active
risk_level: low
depends_on: []
referenced_by: [routing-index, pos-onboarding]
---

# Glossary — How TechNova Talks

| Term | Meaning |
|---|---|
| **Nova** | Prefix for everything: services (nova-checkout), tickets (NOVA-1842), Slack bots. |
| **NovaCommerce** | Our product — B2B commerce SaaS for Indian retailers. |
| **Tenant / Seller** | One retailer customer = one tenant. All data is tenant-scoped (`tenant_id` everywhere). |
| **Core services / Tier-0** | checkout, payments, identity. Money + login. Highest care, blue-green deploys. |
| **Checkout flow** | cart → address → payment selection → UPI/card → confirmation. Our single most monitored path. |
| **UPI intent** | Deep-link checkout on mobile that opens the user's UPI app. 68% of our payment volume. |
| **Money path** | Any code touching payment, refund, settlement, ledger. 95% test coverage required. |
| **SEV-1..4** | Incident severity, see pos-incident-management. "This is a sev-one" = drop everything. |
| **IC / Ops / Comms / Scribe** | Incident roles. IC commands, Ops types, Comms talks, Scribe writes timeline. |
| **Buddy** | Onboarding mentor for a new joiner (not their manager), see pos-onboarding. |
| **ADR** | Architecture Decision Record — a short doc in /docs/adr/ explaining WHY we chose something. Required for new services, new DBs, new frameworks. |
| **Position file** | A file in this knowledge base stating the company's official stance (pos-*). The AI cites these. |
| **Recipe** | Instructions for HOW the AI should think/route/answer. Contains no company facts. |
| **SME** | Subject Matter Expert = senior engineer authorized to correct the AI (permission: `correct`/`approve`). |
| **Knowledge gap** | A question the AI couldn't answer from positions. Logged, triaged weekly by SMEs. |
| **Correction (COR-xxx)** | An SME's fix to a wrong AI answer; compiled into a position-file diff, tested, approved, merged. |
| **Regression suite** | The 50 Q&A tests that run after every correction so old answers never break. |
| **Deploy window** | Mon–Thu 10:00–16:00 IST. Say it with me: no Friday deploys. |
| **Sale freeze** | Code freeze 2 days before + during Big Billion Days / Diwali sale. Hotfixes only. |
| **Single-flight / coalescing** | Collapsing duplicate cache-miss queries into one DB call (pos-caching). |
| **Outbox pattern** | Reliable events: write DB + event in one transaction, publisher drains the outbox table (pos-architecture). |
| **Good-first-issue** | Jira label for onboarding-sized tickets. |
| **p95 / p99** | Latency percentiles. Budgets in pos-performance. |
| **Staging** | Pre-prod env with synthetic data. Prod data in staging = SEV-1. |
