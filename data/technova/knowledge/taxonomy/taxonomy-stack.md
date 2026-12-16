---
id: taxonomy-stack
title: Approved Technology Stack
version: 1.4.0
owner: Vikram Malhotra (Principal Engineer)
last_reviewed: 2026-10-30
status: active
risk_level: medium
depends_on: []
referenced_by:
- pos-api-design
- pos-database-choice
related_to:
- pos-architecture
- pos-database-choice
---

# Approved Stack (and what is NOT approved)

Status legend: ✅ Approved · 🧪 Trial (needs ADR) · 🚫 Banned/Deprecated

## Languages & Runtimes

| Tech | Status | Notes |
|---|---|---|
| TypeScript (Node 22 LTS) | ✅ | Default for services & frontend. Strict mode, no `any` in new code. |
| Python 3.12 (FastAPI) | ✅ | Data/AI services only. mypy strict. |
| Go | 🧪 | Trial for high-throughput search indexer. Needs ADR + Sameer's sign-off. |
| Java, PHP, Ruby | 🚫 | No new usage. Legacy PHP seller-portal sunset in Q2 2027. |

## Frontend

| Tech | Status | Notes |
|---|---|---|
| Next.js 15 + React 19 | ✅ | App Router. |
| Tailwind CSS | ✅ | No new CSS-in-JS. |
| TanStack Query | ✅ | All server state. |
| Redux | 🚫 | Removed 2025; don't reintroduce. |
| Angular, Vue | 🚫 | Not our stack. |

## Data & Storage

| Tech | Status | Notes |
|---|---|---|
| PostgreSQL 16 | ✅ | Default for everything (pos-database-choice). |
| MongoDB 7 | 🧪 | ONLY catalog seller-attributes. New collections need Vikram's OK. |
| Redis 7 | ✅ | Cache/sessions only, never source of truth. |
| Elasticsearch 8 | ✅ | Search only, fed by events. |
| ClickHouse | 🧪 | Analytics trial for nova-reports. |
| DynamoDB, Cassandra, MySQL | 🚫 | Not approved. |

## Messaging & Jobs

| Tech | Status | Notes |
|---|---|---|
| RabbitMQ | ✅ | Default async messaging (pos-architecture). |
| BullMQ (Redis) | ✅ | In-service background jobs only. |
| Kafka | 🚫 | Overkill at our scale; revisit only with ADR + 2-team need. |
| Cron on servers | 🚫 | Use K8s CronJobs with alerts, never box-cron. |

## Infra & Tools

| Tech | Status | Notes |
|---|---|---|
| AWS ap-south-1, EKS, Terraform | ✅ | No manual console changes to prod. Terraform PR or it didn't happen. |
| GitHub Actions | ✅ | CI/CD. |
| Unleash | ✅ | Feature flags. |
| Grafana/Loki/Tempo/PagerDuty | ✅ | Observability + paging. |
| Heroku, Firebase | 🚫 | Not for company workloads. |
| Any LLM API with customer data | 🚫 | Only approved vendors via Data & AI team (data-processing agreement required). |

## Adding Something New

1. Check this file. 2. If absent → write a 1-page ADR (problem, options, decision, ops cost). 3. Vikram + relevant lead approve. 4. It lands here as 🧪 Trial with an expiry date. Trials that expire silently get removed — use it or lose it.
