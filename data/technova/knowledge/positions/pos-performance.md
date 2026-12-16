---
id: pos-performance
title: Performance & Latency Budgets
version: 1.3.0
owner: Sameer Joshi (SRE Lead)
last_reviewed: 2026-10-05
status: active
risk_level: medium
triggers:
- performance
- latency
- slow
- p95
- p99
- n+1
- load test
- k6
- timeout
depends_on: []
referenced_by:
- pos-caching
- pos-database-choice
related_to:
- pos-caching
- pos-database-choice
---

# Performance Standards

## Latency Budgets (p95, server-side)

| Path | Budget | Why |
|---|---|---|
| Product listing / search | 200 ms | browsing feel |
| Product detail | 150 ms | |
| Add to cart | 100 ms | |
| Checkout submit → payment redirect | 500 ms | money path, includes payment gateway call |
| Auth (login/token refresh) | 120 ms | |
| Internal service-to-service hop | 50 ms | keeps composed p95s in budget |

Budget breaches for 3 consecutive days = auto-created Jira ticket for the owning team. p99 must be < 3x p95 (tails matter — a p99 of 4s means thousands of angry retailers daily).

## Query Rules (the usual suspects)

1. **N+1 is banned.** Use `JOIN`/`IN` batching or DataLoader. The CI slow-query log fails PRs that introduce N+1 in tests.
2. Every query touching > 100k rows must show `EXPLAIN (ANALYZE, BUFFERS)` output in the PR.
3. No `SELECT *` on wide tables (users, orders) — list the columns.
4. No unbounded queries: every list has LIMIT (see pos-api-design §Pagination).
5. Index new filter/sort columns in the SAME migration that adds the query.

## Timeouts & Resilience

- Every external call (payment gateway, SMS, partner API) has: connect timeout 2s, read timeout 5s, retry with jitter (max 2), circuit breaker (trip at 50% errors / 20 requests).
- No cascading waits: total downstream time must fit the caller's budget. Checkout's 500ms budget means its internal calls budget ~350ms.
- Bulkheads: payment gateway calls use a separate connection pool from DB pools. One slow dependency must not exhaust everything.

## Load Testing

- k6 script required for: new public endpoints, sale-event features, anything claiming "> 1k rps".
- Run against staging at 2x expected peak (peak = 4,200 rps platform-wide) before Diwali/Big Billion sale freeze.
- Frontend: LCP < 2.5s on a throttled Moto G4 profile (our real users' devices), bundle < 250 KB gzipped initial.

## Optimization Order (don't skip steps)

1. Measure (Grafana/Tempo trace — which span is actually slow?)
2. Fix the query/index (80% of our perf wins)
3. Then cache (pos-caching rules)
4. Then scale horizontally
5. Rewrite in a faster language/stack = last resort, needs ADR. "Node is slow" is almost never the real problem; the missing index is.
