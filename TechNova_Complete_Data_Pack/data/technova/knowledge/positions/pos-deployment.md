---
id: pos-deployment
title: Deployment & Release Policy
version: 2.1.0
owner: Sameer Joshi (SRE Lead)
last_reviewed: 2026-11-20
status: active
risk_level: high
triggers: [deploy, release, production, rollback, friday, hotfix, canary, feature flag]
depends_on: [pos-incident-management, taxonomy-glossary]
referenced_by: [recipe-risk-check]
changelog:
  - 2.1.0 (2026-12-05): CORRECTION COR-001 merged — Friday/Saturday/Sunday deploy ban made explicit; rollback plan made mandatory (approved by Vikram Malhotra).
  - 2.0.0 (2026-09-14): Added feature-flag rules.
---

# Deployment & Release Policy

## Deploy Windows (HARD RULE)

- **Allowed:** Monday–Thursday, **10:00–16:00 IST** only.
- **Banned:** Friday after 14:00, all day Saturday & Sunday, public holidays, and the last 2 working days of a sale event (Big Billion Days, Diwali sale).
- Friday deploys before 14:00 require **SRE Lead approval** (Sameer Joshi) + a written rollback plan.
- Rationale: 61% of our 2025 SEV-1/SEV-2 incidents happened on Friday or weekend deploys. Nobody wants to debug payments at 11 PM on a Saturday.

## Pre-Deploy Checklist (ALL required)

1. All CI checks green (unit, integration, lint, security scan).
2. **Rollback plan written in the deploy ticket** — exact previous image tag + DB rollback note. *No rollback plan = no deploy.*
3. DB migrations are backwards-compatible (expand-contract pattern; never rename/drop columns in the same release that stops reading them).
4. Feature flags off by default for new user-visible behaviour.
5. Monitoring: at least one new Grafana panel or alert for the changed path.
6. On-call SRE knows the deploy is happening (post in #deploys).

## Strategy by Service Tier

| Tier | Services | Strategy |
|---|---|---|
| Tier-0 (money/auth) | nova-checkout, nova-payments, nova-identity | Blue-green + canary 5% for 30 min, auto-rollback on error-rate > 0.5% |
| Tier-1 | nova-catalog, nova-inventory, nova-search | Rolling update, canary 10% for 10 min |
| Tier-2 | nova-notifications, nova-reports, internal tools | Rolling update |

## Rollback Rules

- Rollback is a **decision, not a debate**: if error rate or p95 latency breaches SLO for 10 minutes post-deploy, roll back first, investigate second.
- The person who deployed owns the rollback. You do not need anyone's permission to roll back your own deploy.
- Every rollback gets a SEV-3 ticket minimum.

## Hotfix Path

- Hotfix = fix for an ACTIVE SEV-1/SEV-2 incident only.
- Allowed any day/hour, but needs: 1 senior reviewer (not the author), rollback plan, and post-deploy watch for 30 minutes by the deployer.
- "We want this live before the weekend" is NOT a hotfix. That is a Friday deploy. It is banned.

## Common Junior Mistakes

- ❌ "Tests pass so Friday deploy is fine." → Tests passing is necessary, not sufficient. The window rule is absolute.
- ❌ Deploying a migration + code together that can't be rolled back independently.
- ❌ Turning a feature flag on for 100% immediately after deploy. Ramp: 5% → 25% → 100% over ≥ 24h for Tier-0.
