---
id: pos-onboarding
title: New Engineer Onboarding (First 14 Days)
version: 1.6.0
owner: Ritika Bose (EM, Mobile) — onboarding program
last_reviewed: 2026-11-01
status: active
risk_level: low
triggers:
- onboarding
- first week
- new joiner
- buddy
- starter task
- access
depends_on:
- taxonomy-org
- pos-git-branching
referenced_by: []
---

# Onboarding — First 14 Days

## Day 1

- Laptop + accounts: Google Workspace, GitHub (org: technova-labs), Jira, Slack, 1Password vault invite.
- Buddy assigned (a mid-level engineer, NOT your manager). Buddy = "any stupid question goes to me first".
- Read: this knowledge base's `taxonomy-org` (who's who) and `gateway` (how the AI assistant behaves).
- Access requests: single Jira ticket template `ACCESS-NEW-JOINER` — grants staging, Grafana read, Vault dev namespace. Production access comes after Day-14 checklist, never before.

## Days 2–3: Environment + First PR

- Clone `nova-starter-dev`: `pnpm i && docker compose up` gives you the full local stack (Postgres, Redis, RabbitMQ, all services) in ~10 min. If it takes longer, file a ticket against onboarding — setup pain is a bug we fix, not a hazing ritual.
- **First PR by end of Day 3**, mandatory: pick a `good-first-issue` (docs fix, copy fix, small bug). Goal is the full loop: branch → PR → review → merge → see it on staging.
- Shadow your buddy's code review as a reviewer (read-only) on at least 2 PRs.

## Week 1

- Walkthrough sessions (buddy schedules): architecture tour (pos-architecture), deploy pipeline demo, incident channel etiquette (read pos-incident-management — you'll shadow an on-call week in week 3).
- Complete: security basics module (pos-security + secret-handling quiz, pass ≥ 90%).
- Ask the Second Brain AI at least 10 questions and rate the answers — your ratings train the correction pipeline.

## Week 2: Real Ticket

- One small feature ticket (`NOVA-xxxx`, sized ≤ 3 days by your EM), full ownership: design note in ticket → PR → deploy in a Mon–Thu window (pos-deployment) with buddy as reviewer.
- Day 14: 30-min check-in with EM + buddy. Outcomes: production access granted, on-call shadowing starts, first real feature ticket assigned.

## Onboarding Success Criteria (for the buddy/EM, not you)

- First PR merged ≤ Day 3 · First deploy ≤ Day 10 · Can explain what our 8 services do · Knows the SEV levels and #incidents etiquette · Has asked ≥ 20 questions (asking fewer = red flag on US, not you).

## Culture Note

There is no "you should already know this" at TechNova. Every question a junior asks that we answer verbally and never write down becomes tomorrow's knowledge gap — which is literally why this Second Brain exists. Write it down, or tell the AI's owners so they write it down.
