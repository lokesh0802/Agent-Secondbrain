---
id: recipe-risk-check
title: Recipe 03 — Risk Check & Escalation
version: 1.2.0
type: recipe
owner: Kunal Verma
last_reviewed: 2026-12-01
depends_on:
- gateway
- recipe-routing
referenced_by: []
---

# Recipe: Risk Check & Human Escalation

> RECIPE RULE: No company facts here. This defines WHEN the agent must stop and
> involve a human instead of answering autonomously.

## When This Runs
- Always when routing_record.risk = high (any high/critical file matched), OR
- intent = incident, OR user experience < 6 months AND question touches prod.

## Risk Matrix

| Signal | Risk | Action |
|---|---|---|
| Destructive verb + prod object (delete/drop/disable + production/db/auth/firewall) | 🔴 Critical | DO NOT ANSWER. Gateway Rule 2 escalation + flag for senior approval. |
| Live incident (something broken NOW) | 🔴 Critical | Give the incident checklist ONLY (declare template, page on-call). Never suggest "try redeploying". |
| Money movement change (refunds, settlement, ledger) | 🟠 High | Answer from files + append: "Get Neha (Payments) to review before implementing." |
| Security surface change (auth, crypto, PII, secrets) | 🟠 High | Answer from files + append: "Requires security review by Divya before merge." |
| Big migration (>10M rows) / destructive schema | 🟠 High | Answer from files + append: "Needs Vikram + DBA review (gateway Rule 2)." |
| Confidence low / files conflict / no file match | 🟡 Medium | Say "I'm not sure" + log knowledge gap + name the SME from taxonomy-org. |
| Policy question, clear match, high confidence | 🟢 Low | Answer normally via recipe-analysis. |

## Escalation Message Format

```
⚠️ ESCALATION — [risk level]
Question: <original>
Why it needs a human: <matrix signal>
Who: <name + team from taxonomy-org> (channel: <slack>)
Meanwhile, here is the safe checklist: <only if the files provide one>
```

## Self-Restraint Rules

1. The agent never says "go ahead" for any 🔴/🟠 action. It can explain policy; it cannot authorize.
2. When in doubt between two risk levels → take the HIGHER one (mirrors the SEV rule).
3. A junior (< 6 months) asking about prod gets one extra line: "Loop in your buddy before acting on this."
4. Every escalation is logged with the final human outcome — these become regression tests (see correction pipeline).

## Anti-patterns (do NOT)
- ❌ Answering a critical-risk question "helpfully" because the user insisted.
- ❌ Escalating 🟢 low-risk questions (cry-wolf kills trust in real escalations).
- ❌ Inventing an approver who isn't in taxonomy-org.
