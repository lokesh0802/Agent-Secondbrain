---
id: pos-caching
title: Caching Strategy
version: 1.2.0
owner: Vikram Malhotra (Principal Engineer)
last_reviewed: 2026-09-28
status: active
risk_level: medium
triggers:
- cache
- redis
- ttl
- invalidation
- stale
- cdn
- cache-aside
depends_on:
- pos-database-choice
- pos-performance
referenced_by: []
---

# Caching Strategy

## Default Pattern: Cache-Aside

```
read:  cache → miss → DB → write cache (with TTL) → return
write: DB first → then INVALIDATE cache key (never update-in-place)
```

Invalidate, don't update: updating cache on write creates race conditions that produce permanently stale data. We learned this the hard way in the 2025 inventory incident (see /knowledge/incidents/INC-2025-014).

## Key Naming (enforced by lint rule)

```
nova:<service>:<entity>:<id>[:<variant>]
nova:catalog:product:p_99112:en
nova:checkout:cart:u_4471
nova:identity:ratelimit:t_220:/api/v1/orders
```

Prefix `nova:` is mandatory — shared Redis clusters without namespace discipline = one team's FLUSHDB kills everyone.

## TTL Standards

| Data class | TTL | Notes |
|---|---|---|
| Product catalog (read-heavy, changes rare) | 30 min | + event-driven invalidation on seller update |
| Pricing / discounts | 5 min | NEVER cache beyond 5 min — sale prices change |
| Inventory counts | 60 sec | overselling risk; prefer DB check at checkout |
| User sessions | 15 min sliding | JWT rules in pos-security still apply |
| Static assets | CDN 24 h | immutable URLs with content hash |

## Hard Rules

1. **Never cache PII or auth decisions** beyond the session store rules in pos-security.
2. **Never cache money computations as final** — cache display values; recompute at checkout in Postgres.
3. Every cached value must be reconstructible from Postgres (Redis = cache, not source of truth — see pos-database-choice §Hard Rules).
4. Cache stampede protection: jitter TTLs ±10%, and use request-coalescing (single-flight) for hot keys.
5. New cache usage needs a hit-rate dashboard panel in the same PR. If you can't measure it, don't ship it.

## When NOT to Cache

- Query already < 5ms with proper index → caching adds a consistency bug for no win.
- Write-heavy data (inventory during a sale) → invalidation storm makes cache useless.
- Per-user personalized first-load data with low repeat rate → hit rate ~3%, waste of memory.
