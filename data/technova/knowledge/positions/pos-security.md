---
id: pos-security
title: Security Policy for Engineers
version: 2.0.1
owner: Divya Nair (Security Lead)
last_reviewed: 2026-11-25
status: active
risk_level: critical
triggers:
- security
- secrets
- jwt
- auth
- rbac
- encryption
- pii
- owasp
depends_on:
- gateway
- taxonomy-org
referenced_by:
- pos-api-design
---

# Security Policy for Engineers

## Secrets (ZERO TOLERANCE)

1. Secrets live in **AWS Secrets Manager** (prod) / **Vault** (staging). NEVER in: code, `.env` committed to git, Slack, Jira, logs, or this AI chat.
2. If a secret is committed to git: rotate it within 1 hour, file a SEV-3, and scrub history with `git filter-repo`. Force-push warnings go to #security.
3. Pre-commit secret scanning (gitleaks) is mandatory in CI. Disabling it = SEV-2 incident, not a "quick fix".

## Authentication & Sessions

- JWT access tokens: **15 min** expiry. Refresh tokens: **7 days**, rotating, stored httpOnly + Secure + SameSite=Strict cookies (never localStorage).
- All auth flows go through `nova-identity`. Services validate JWTs with the shared JWKS; nobody implements their own login.
- Service-to-service: mTLS inside the mesh + short-lived workload tokens. Shared "service passwords" are banned.

## Authorization (RBAC)

- Roles: `owner`, `admin`, `manager`, `staff`, `customer`, `support`, `readonly`.
- Every endpoint declares its minimum role in the route decorator. Default-deny: if no role is declared, the endpoint returns 403 — the framework enforces this.
- Tenant isolation: every query MUST include `tenant_id`. Cross-tenant access is the #1 thing security review looks for.

## PII & Data Handling

- PII fields (name, phone, email, address, GSTIN): encrypted at rest (pgcrypto column-level for phone/GSTIN), masked in logs and in the AI chat.
- Never log: tokens, passwords, full card numbers (PAN last-4 only), UPI VPA in full, Aadhaar (we never store Aadhaar — full stop).
- Test/staging environments use the **anonymized synthetic dataset** only. Copying prod data to staging = SEV-1.

## Dependency & Code Security

- Dependabot + weekly `npm audit`/`pip-audit`. Critical CVE: patch within 48h. High: within 2 weeks.
- No new dependency without: license check (only MIT/Apache-2.0/BSD; GPL needs legal), maintainer activity check, bundle-size check for frontend.

## Security Review Triggers

You MUST get Divya's review before merging if your PR touches: auth, payments, PII columns, cryptography, file upload, or any endpoint that is public without auth.

## Common Junior Mistakes

- ❌ Putting JWT in localStorage (XSS-stealable). Use httpOnly cookies.
- ❌ `SELECT *` on users table then returning it in an API response. Use DTOs/serializers that whitelist fields.
- ❌ Hardcoding a "temporary" API key "just for local testing". Use the dev Vault namespace.
