---
id: runbook-release
title: Release Readiness Runbook (demo supplement)
owner: Sameer Joshi
service: nova-checkout
date: 2026-12-11
authority: supplemental
---
# Release readiness

This supplemental demo runbook summarizes the supplied pos-deployment policy. The current wiki policy always takes precedence.

Verify the normal release window and any sale freeze before scheduling. Record the exact previous image tag and database rollback note in the deploy ticket. Confirm green CI checks, backwards-compatible migrations, feature flags off, and monitoring for the changed path. Notify on-call in #deploys. Tier-0 uses blue-green with a 5% canary for 30 minutes. The policy owner must review exceptions; this document cannot authorize a deployment.
