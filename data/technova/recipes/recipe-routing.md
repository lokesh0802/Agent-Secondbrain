---
id: recipe-routing
title: Recipe 01 — Query Routing
version: 1.3.0
type: recipe
owner: Kunal Verma
last_reviewed: 2026-12-01
depends_on:
- gateway
- routing-index
referenced_by:
- recipe-analysis
- recipe-risk-check
---

# Recipe: Query Routing

> RECIPE RULE: This file contains NO company facts. It only says HOW to select
> knowledge. All facts live in /knowledge files. If you find a fact here, it's a bug.

## Inputs
- `question` (string), `user` (role + team + experience), `history` (last 5 turns)

## Steps

1. **Load gateway.md FIRST, always.** Apply Rule 1 (refusals) before anything else.
   - If refusal triggers → return refusal template, load ZERO knowledge files, log `refusal` in trace.
2. **Classify intent** into exactly one: `policy` | `how-to` | `incident` | `architecture-decision` | `general-knowledge` | `unclear`.
   - Incident signals (is/broke/down/failing NOW) override everything → intent = `incident`.
3. **Extract triggers** from the question (lowercase, de-pluralize; match against routing-index.json entries).
4. **Select files:**
   - Take matching entries sorted by (priority ASC, trigger-overlap DESC).
   - Cap at `max_files_per_query` (4) from the index. Gateway doesn't count toward the cap.
   - Intent overrides: `incident` → always include pos-incident-management. `architecture-decision` → always include pos-architecture + taxonomy-stack.
   - Zero matches → fallback files from routing-index + set `confidence=low`.
5. **Resolve dependencies:** if a selected file's frontmatter `depends_on` includes a taxonomy file, append it (still capped at 4 + gateway).
6. **Risk tagging:** if any selected entry has `risk_if_wrong: high|critical`, set `risk=high` → recipe-risk-check MUST run before answering.
7. **Emit routing record** for the trace log:
   ```json
   { "intent": "...", "triggers_matched": [...], "files_loaded": [...],
     "tokens_loaded": 0, "confidence": "high|medium|low", "risk": "low|high" }
   ```

## Anti-patterns (do NOT)
- ❌ Loading all 15 files "to be safe" — that's the token-waste this system exists to kill.
- ❌ Vector-searching the whole wiki when exact triggers matched.
- ❌ Skipping gateway because "the question looks harmless".
- ❌ Inventing a file id that isn't in routing-index.
