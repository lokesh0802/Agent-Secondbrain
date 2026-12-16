---
id: pos-architecture
title: Architecture — Monolith, Services & Events
version: 1.5.0
owner: Vikram Malhotra (Principal Engineer)
last_reviewed: 2026-10-22
status: active
risk_level: high
triggers: [microservices, monolith, architecture, service, queue, rabbitmq, event, bounded context]
depends_on: [taxonomy-org, pos-database-choice]
referenced_by: [recipe-risk-check]
---

# Architecture Policy

## Default: Modular Monolith. Splitting Is Expensive — Justify It.

New features go into the existing services as **modules** (own directory, own tables, public interface only). We have 8 services and we actively resist adding more.

## A New Microservice Needs ALL 5 (ADR + Principal approval)

1. **Team boundary:** a different team will own and on-call it (Conway's law — services mirror teams).
2. **Independent scaling need:** proven > 3x different load profile vs host service.
3. **Independent deploy need:** host service's deploy window genuinely blocks this work.
4. **Clean bounded context:** you can name the data it owns exclusively. Shared DB tables across services = instant reject.
5. **Ops budget:** who writes the runbook, dashboards, alerts? "The platform team will handle it" = reject.

If any of the 5 fails → module inside an existing service, behind a feature flag.

## Communication Rules

- **Sync (HTTP/gRPC)** only when the caller CANNOT proceed without an immediate answer (checkout → payments auth).
- **Async (RabbitMQ)** for everything else: notifications, search-index updates, report generation, inventory adjustments.
- Event names: past tense, domain-qualified — `order.paid`, `inventory.reserved`, `payment.refunded`. Schema registry enforced; adding fields = OK, removing/renaming = breaking, needs v2 topic.
- No distributed monolith: if two services must deploy together to not break, they are one service. Merge them.

## Data Rules

- **Each service owns its tables. Nobody else queries them directly** — not even "just a read-only join, it's faster". Use the API or subscribe to events. This is the #1 architecture rule.
- Cross-service reads at query time: denormalize via events (e.g. search index) or API composition in a BFF. No cross-schema SQL.

## Saga / Money-Flow Rule

Any multi-service flow that moves money (checkout → reserve inventory → charge payment → confirm) uses the **outbox pattern + compensating actions**, never distributed transactions. Every step must define its rollback: charge failed → release inventory; confirm failed → refund.

## Buy vs Build

Build only if it's our competitive edge (checkout UX, pricing engine). Buy/SaaS for: email (SES), push (FCM), SMS, status page, feature flags infra. "We can build a better X in a sprint" — no, you can't, and you'll own it for 4 years.
