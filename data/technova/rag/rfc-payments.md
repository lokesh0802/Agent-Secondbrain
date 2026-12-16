---
id: rfc-payments
title: Payment Reliability RFC (demo supplement)
owner: Neha Agarwal
service: nova-payments
date: 2026-12-11
authority: supplemental
---
# Payment reliability reference

This illustrative RFC summarizes the supplied API and architecture positions; it is not a real internal RFC.

Every POST that moves money or creates an entity accepts an Idempotency-Key and replays safely. Multi-service money flows use the outbox pattern and compensating actions. Each step defines rollback behavior: if charging fails, release inventory; if confirmation fails, refund. Payment and refund state remain in Postgres. Changes to money movement require Payments review and applicable Security review. Current wiki positions govern any conflict.
