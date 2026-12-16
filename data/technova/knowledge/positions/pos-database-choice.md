---
id: pos-database-choice
title: Database Selection Policy
version: 1.4.0
owner: Vikram Malhotra (Principal Engineer)
last_reviewed: 2026-10-30
status: active
risk_level: medium
triggers:
- database
- postgres
- mongodb
- redis
- elasticsearch
- schema
- sql
- nosql
depends_on:
- taxonomy-stack
- pos-performance
referenced_by:
- pos-architecture
- pos-caching
---

# Database Selection Policy

## Default Answer

**PostgreSQL 16 is the default for ALL new data at TechNova.**
You need a written exception (ADR + Principal Engineer approval) to use anything else.

## Decision Table

| Data shape | Store | Example in NovaCommerce |
|---|---|---|
| Relational, transactional, needs ACID | **PostgreSQL** | orders, users, payments, inventory ledger |
| Sparse, vendor-defined, highly variable attributes | **MongoDB** | catalog product attributes (each seller's schema differs) |
| Ephemeral, sub-ms reads, TTL-able | **Redis** | sessions, cart, rate-limit counters, cache-aside |
| Full-text / faceted search | **Elasticsearch** | product search, order search for support |
| Analytics, big aggregations | Postgres read replica → later ClickHouse (trial) | reports, dashboards |

## Hard Rules

1. **Money never lives outside Postgres.** Payment state, refunds, settlements = Postgres with serializable isolation on balance-affecting transactions.
2. MongoDB is allowed ONLY for `nova-catalog` seller-defined attributes. New Mongo collections need Vikram's approval.
3. Redis is a cache, not a database of record. Anything in Redis must be reconstructible from Postgres.
4. Every new table needs: owner team, expected row count at 12 months, and an index plan in the PR description.
5. Tables projected > 10M rows in 12 months must be designed for partitioning from day one (partition by created_at monthly).

## Why Not X? (FAQ juniors ask)

- **"Why not Mongo for orders, it's flexible?"** Orders have invariants (totals, states, refunds). Flexibility is the enemy here. Postgres JSONB covers 90% of "flexible" needs anyway.
- **"Why not DynamoDB?"** Not in approved stack; team has no ops experience; local dev story is painful. See taxonomy-stack.
- **"Can I use Redis as a queue?"** No. RabbitMQ for queues. Redis streams only for ephemeral pub/sub inside one service.

## Migration Rule

Any migration touching a table > 10M rows: use `CREATE INDEX CONCURRENTLY`, never lock writes, and needs DBA review (see gateway Rule 2).
