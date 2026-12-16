---
id: pos-api-design
title: API Design Standards
version: 1.6.0
owner: Vikram Malhotra (Principal Engineer)
last_reviewed: 2026-11-02
status: active
risk_level: medium
triggers: [api, endpoint, rest, versioning, error format, pagination, rate limit]
depends_on: [taxonomy-stack, pos-security]
referenced_by: [recipe-analysis]
---

# API Design Standards

## Non-Negotiables

1. **REST over HTTP/2, JSON only.** GraphQL is banned for public APIs (allowed internally for nova-reports BFF only, trial status).
2. **Versioning:** path-based `/api/v1/...`. Breaking change = `/api/v2`, keep v1 alive ≥ 6 months for partner APIs.
3. **Naming:** plural nouns, kebab-case paths (`/api/v1/order-items`), camelCase JSON bodies.
4. **Idempotency:** every POST that moves money or creates an entity MUST accept `Idempotency-Key` header and replay safely.

## Standard Error Envelope

Every 4xx/5xx returns exactly this shape — no exceptions, no HTML:

```json
{
  "error": {
    "code": "ORDER_NOT_FOUND",
    "message": "Order ord_8f3k2 does not exist or you lack access.",
    "details": { "orderId": "ord_8f3k2" },
    "traceId": "trc_91ab77c",
    "docUrl": "https://docs.technova.dev/errors/ORDER_NOT_FOUND"
  }
}
```

Status code rules: 400 validation, 401 unauthenticated, 403 not allowed, 404 missing/no-access, 409 conflict (idempotency/state), 422 business-rule violation, 429 rate limited, 500 unexpected. Never 200-with-error-in-body.

## Pagination

- List endpoints use `?page=1&limit=20` (limit max 100) and return:

```json
{ "data": [...], "meta": { "page": 1, "limit": 20, "totalItems": 4310, "totalPages": 216 } }
```

- Cursor pagination only where datasets are huge and append-only (audit logs, events).

## Rate Limits (default per tenant)

| Tier | Limit |
|---|---|
| Public partner APIs | 60 req/min |
| Authenticated app APIs | 300 req/min |
| Internal service-to-service | 2000 req/min |

429 responses include `Retry-After` header. Limits live in API gateway config, not in service code.

## Webhooks (outbound)

- Signed with HMAC-SHA256 (`X-Nova-Signature`), 5s timeout, exponential retry 1m/5m/30m/2h/8h, then dead-letter + support ticket.

## Health Endpoints

Every service exposes `/healthz` (liveness, no deps) and `/readyz` (checks DB/cache connections). K8s probes use these; don't invent new ones.
