---
id: pos-incident-management
title: Incident Management & On-Call
version: 1.3.0
owner: Sameer Joshi (SRE Lead)
last_reviewed: 2026-11-18
status: active
risk_level: critical
triggers:
- incident
- down
- outage
- sev
- on-call
- postmortem
- rca
- alert
depends_on:
- taxonomy-org
referenced_by:
- pos-deployment
related_to:
- pos-deployment
---

# Incident Management & On-Call

## Severity Levels

| SEV | Definition | Example | Response SLA | Who acts |
|---|---|---|---|---|
| SEV-1 | Core business down, money not moving | checkout down, payments failing > 5% | Ack ≤ 5 min, all-hands on Tier-0 teams | IC = on-call SRE, comm lead = EM |
| SEV-2 | Major feature degraded, workaround exists | search returning stale results, one payment method failing | Ack ≤ 15 min | IC = on-call of affected team |
| SEV-3 | Minor impact, internal or single tenant | one seller's webhook retries exhausted | Ack ≤ 4 h, fix in 2 business days | Team backlog |
| SEV-4 | No customer impact | report job failed, will self-heal | Next sprint | Team backlog |

**Rule: when in doubt, declare one level HIGHER.** Downgrading is cheap; a missed SEV-1 is not.

## If You Are a Junior and Something Breaks

1. **Do not panic-fix.** Do not redeploy "to see if it helps".
2. Check Grafana's `nova-overview` dashboard — is it real or one noisy alert?
3. Declare in #incidents with this template:
   `[SEV-?] <service> — <symptom> — since <time> — impact: <who/what>`
4. Page the on-call SRE via PagerDuty (button on the dashboard; don't DM people).
5. You are not expected to fix it. You ARE expected to stay in the channel and write the timeline.

## Incident Roles (never combine on SEV-1)

- **IC (Incident Commander):** runs the incident, delegates, does not type fixes.
- **Ops:** hands on keyboard, only acts on IC's direction.
- **Comms:** updates status page + stakeholder channel every 30 min.
- **Scribe:** timeline of every action with timestamps.

## Mitigation Order (always in this order)

1. Roll back the last deploy (61% of incidents are deploy-related — check #deploys first).
2. Feature-flag OFF the suspect feature.
3. Scale / restart (buys time, not a fix).
4. Only then: debug root cause.

## Postmortem

- Blameless, written within **48 hours**, published to /knowledge/incidents/.
- Must contain: timeline, root cause (5 whys), customer impact (minutes + ₹), action items with owners and due dates.
- Action items are tracked in Jira with label `postmortem`; EM reviews open items weekly. An incident without closed action items will repeat — we treat repeats as process failures, not people failures.

## On-Call

- Rotation: weekly, 1 primary + 1 secondary per team. Juniors (< 1 year) shadow only, never primary.
- Handover meeting every Monday 10:00 with open incidents + ongoing risks.
- Compensation: on-call allowance + comp-off for night pages, per HR policy (not tracked here).
