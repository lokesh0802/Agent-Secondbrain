---
id: pos-testing
title: Testing Standards
version: 1.7.0
owner: Manish Tyagi (QA Lead)
last_reviewed: 2026-11-15
status: active
risk_level: medium
triggers: [test, unit, integration, e2e, coverage, jest, pytest, playwright, flaky]
depends_on: [pos-code-review]
referenced_by: [recipe-analysis]
---

# Testing Standards

## The Pyramid (our ratios)

- **~70% unit** — Jest (TS) / pytest (Python). No network, no DB, run in ms.
- **~20% integration** — Testcontainers (real Postgres/Redis in CI). Test repos, queues, API handlers against real deps.
- **~10% E2E** — Playwright. Only for money paths: signup → add to cart → checkout → UPI payment → order confirmation. ~25 flows total, not 250.

## Coverage Rules

- New code: **≥ 80% line coverage** enforced in CI (per-PR diff coverage, not repo-wide average).
- Money paths (payments, refunds, ledger): ≥ 95% + property-based tests on rounding/allocation logic.
- Coverage is a floor, not a goal. 100% coverage with no assertions is worse than 80% with good ones.

## What to Test (priority order)

1. Business rules & edge cases (totals, discounts, GST rounding to 2 decimals, half-up).
2. Error paths (timeout, 4xx/5xx from downstream, idempotency replay, partial failure).
3. State transitions (order: created → paid → shipped → delivered; illegal transitions must throw).
4. Contract tests for every public API (schema snapshots in `/contracts`).
5. Happy path (yes, last — it's the least likely to break silently).

## Naming & Structure

`describe('CartService.applyCoupon')` → `it('rejects expired coupon with COUPON_EXPIRED')`.
Arrange–Act–Assert, one behaviour per test. No `test1`, `testFinal`, `testFinalFinal`.

## Flaky Test Policy

1. A test that fails→passes on rerun is quarantined automatically (tag `@flaky`).
2. Quarantined tests block NOTHING for 5 days — then the owning team must fix or delete them.
3. A quarantined test older than 5 days shows up on the EM's weekly report. Chronic flakiness = CI trust erosion = everyone ignores red builds.
4. Common fixes: no `sleep()` (use wait-for-condition), fixed clocks, no test-order dependence, isolated DB per test file.

## Data in Tests

- Use factories/builders (`makeOrder({status:'paid'})`), never hand-crafted 40-line fixtures.
- NEVER use production data. Synthetic dataset generator: `pnpm seed:synthetic`.
