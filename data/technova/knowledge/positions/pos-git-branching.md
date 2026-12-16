---
id: pos-git-branching
title: Git Workflow & Branching
version: 1.5.0
owner: Vikram Malhotra (Principal Engineer)
last_reviewed: 2026-10-12
status: active
risk_level: low
triggers:
- git
- branch
- commit
- merge
- rebase
- pull request
- tag
depends_on:
- pos-code-review
referenced_by:
- pos-onboarding
---

# Git Workflow & Branching

## Model: Trunk-based with short-lived branches

- `main` is always deployable. Protected: no direct push, PR + CI + approvals required.
- Feature branches live **≤ 3 days**. If yours is older, you're building too big — split it behind a feature flag.
- No `develop` branch. No long-running release branches (release = tag on main).

## Branch Naming

```
<type>/<JIRA-ID>-<kebab-summary>
feat/NOVA-1842-upi-intent-checkout
fix/NOVA-1907-cart-total-rounding
chore/NOVA-1933-upgrade-nestjs-11
```

Types: `feat`, `fix`, `chore`, `refactor`, `hotfix`. JIRA ID is mandatory — it links code ↔ ticket ↔ deploy.

## Commits: Conventional Commits

```
feat(checkout): add UPI intent deep-link support

Handles PSP callback with idempotency key from query param.
Refs NOVA-1842
```

- Scopes: service or domain (`checkout`, `payments`, `catalog`, `infra`).
- `BREAKING CHANGE:` footer required if API/DB contract changes.

## Merge Rules

1. **Squash-merge** feature branches into main (one clean commit per PR).
2. Rebase your branch on main before requesting re-review (`git pull --rebase origin main`).
3. Never force-push to `main` or to someone else's branch. Ever.
4. Cherry-pick is only for hotfix backports and must reference the original PR.

## Tags & Releases

- Deploy tags: `v<semver>` cut by CI on merge to main (`v2.41.0`).
- The deploy ticket records the exact tag being shipped AND the previous tag (= your rollback target). This is what pos-deployment's "rollback plan" means mechanically.

## .gitignore Basics

`node_modules/`, `.env*` (except `.env.example`), `dist/`, coverage, IDE files. If you're about to commit something and wonder "should this be ignored?" — yes.
