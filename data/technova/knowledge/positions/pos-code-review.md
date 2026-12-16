---
id: pos-code-review
title: Code Review Standards
version: 1.4.0
owner: Vikram Malhotra (Principal Engineer)
last_reviewed: 2026-11-08
status: active
risk_level: low
triggers:
- code review
- reviewer
- approve
- lgtm
- pr size
- checklist
depends_on: []
referenced_by:
- pos-git-branching
- pos-testing
related_to:
- pos-git-branching
- pos-testing
---

# Code Review Standards

## Approval Rules

| PR touches | Required approvals |
|---|---|
| Normal service code | 1 peer + 1 senior (senior's approval is mandatory) |
| DB migrations | Above + Vikram (or DBA) |
| Auth / payments / PII / crypto | Above + Divya (Security) |
| Infra (Terraform, K8s, CI) | Above + Sameer (SRE) |
| > 800 lines changed | Split the PR. No exceptions for "it's one feature". |

- Author can never self-approve. Bot approvals don't count.
- Review SLA: first response within **4 business hours**. A PR waiting > 1 day gets raised in standup.

## PR Size & Shape

- Target **< 400 lines** changed. Small PRs get reviewed 3x faster and have ~half the defect rate.
- Refactor + behaviour change in one PR = auto "please split".
- Every PR description has: What / Why / How tested / Screenshots (if UI) / Rollback note (if deploy-relevant).

## What Reviewers MUST Check (checklist)

1. Correctness: does it do what the ticket says — and ONLY that?
2. Tests: new logic has unit tests; changed API contract updates integration tests. Coverage of new code ≥ 80%.
3. Security: no secrets, no raw SQL string concat, tenant_id in every query, input validated at the boundary.
4. Performance: no N+1 queries, no unbounded `SELECT`, loops without pagination, missing indexes on new query paths.
5. Observability: errors logged with context (not `console.log`), new endpoint has metrics + traceId propagation.
6. Readability: names explain intent; comments explain WHY not WHAT; no commented-out code blocks.

## Review Etiquette

- Prefix comments: `nit:` (style, optional), `question:`, `blocker:`, `praise:` (do this more).
- Review the code, never the person. "This function is confusing" not "You wrote this wrong".
- Disagreements after 2 rounds → 15-min call, then the senior makes the call. Don't ping-pong in comments for 3 days.
- Junior asking "why is this a blocker?" is always welcome. Reviews are how we teach.

## Auto-Checks (CI must be green BEFORE human review)

lint (eslint/ruff) · typecheck (tsc/mypy) · unit tests · integration tests · gitleaks · dependency audit · preview build for frontend PRs.
