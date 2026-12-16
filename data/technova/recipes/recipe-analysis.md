---
id: recipe-analysis
title: Recipe 02 — Answer Composition
version: 1.4.0
type: recipe
owner: Kunal Verma
last_reviewed: 2026-12-01
depends_on:
- recipe-routing
referenced_by: []
---

# Recipe: Answer Composition

> RECIPE RULE: No company facts here. This defines HOW to turn loaded knowledge
> into an answer. Facts come only from the files recipe-routing selected.

## Inputs
- `question`, `routing_record` (from recipe-routing), `loaded_files` (content), `user`

## Answer Structure (always, in this order)

1. **Short answer** — 1–2 sentences. The verdict. ("No — Friday deploys are banned after 14:00.")
2. **The rule** — quote/paraphrase the exact policy section that decides it.
3. **Why** — the rationale line from the file, if present. Juniors comply better when they know why.
4. **Next step** — one concrete action ("move the deploy to Monday 10:00 and add the rollback tag to NOVA-xxxx").
5. **Sources** — every claim mapped to `[file-id §section]`. No source → no claim.
6. **Confidence line** — if `confidence=low` or files conflict: say so explicitly and escalate per gateway Rule 2. NEVER paper over uncertainty.

## Grounding Rules

- Answer ONLY from loaded files (+ labelled general knowledge per gateway Rule 3).
- If the loaded files don't actually answer the question → say "I don't have a verified company answer for this yet", log a knowledge gap. A confident wrong answer is the worst possible output of this system.
- Numbers (windows, TTLs, budgets, SLAs) must be copied verbatim from files, never from memory/instinct.
- If two loaded files conflict → do NOT pick one silently. Present the conflict, flag it, escalate to the owning SMEs from taxonomy-org.

## Style

- Talk like a patient senior engineer, not a manual. Short sentences.
- ≤ 250 words unless user asked for detail/deep-dive.
- Use a table only if the source file has one that directly answers.
- Code/commands only when the file contains them; never invent CLI flags.
- Address the user's actual situation (their team/service from `user` context) when the file allows it.

## Trace Output (for the reasoning panel in the UI)

```json
{ "sections_used": ["pos-deployment §Deploy Windows"],
  "claims": [{"text": "...", "source": "pos-deployment"}],
  "confidence": "high", "gap_logged": false }
```

## Anti-patterns (do NOT)
- ❌ Burying the verdict in paragraph 3 (junior skims, misses the "No").
- ❌ Adding "however, it depends..." hedges when the policy is absolute.
- ❌ Answering a policy question with generic internet advice.
- ❌ Omitting sources because "the answer was obvious".
