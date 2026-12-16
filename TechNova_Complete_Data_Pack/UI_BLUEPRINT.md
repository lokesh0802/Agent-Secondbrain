# UI Blueprint — TechNova Second Brain AI

> Spec for building **your own** frontend design. Colors, fonts, and layout are yours to decide.
> What this document fixes is the **information architecture**: which data appears on which screen,
> in which order, served by which API. Open `index.html` for the wireframe version,
> and `viewer.html` to browse the dataset while you design.

Dataset: `data/technova/` (15 knowledge files · 3 recipes · 14 personas · 50 regression tests ·
5 traced conversations · 4 correction records · 5-week metrics).

---

## 1. Roles → Screens

| Persona | Permissions | Screens |
|---|---|---|
| Junior / Intern | `ask` | Chat, Answer detail, History |
| Senior / SME | `ask, correct, approve` | + Review Queue, Correction Form, Diff & Checks |
| Admin (builder) | `admin` | + Metrics, Knowledge Browser, Test Runner, Audit Log |

**Demo trick:** role-switcher on the login screen using the 14 personas from
`personas/users.json` — one click shows all three views to a recruiter.

## 2. Screen 1 — Chat (junior, the hero screen)

Layout: history sidebar (left) · answer card (center) · input (bottom).

Answer card renders **in this exact order** (fixed by `recipes/recipe-analysis.md`):

1. **Verdict badge** — answered / refused / escalated (3 distinct visual states)
2. **Short answer** — 1–2 sentences, largest text on the card
3. Collapsible: **The rule · Why · Next step**
4. **Source chips** — every citation `[file-id §section]`, clickable → Knowledge Browser
5. Collapsible: **Reasoning trace** — intent, files loaded, tokens, latency, confidence, risk
6. **Feedback row** — 👍 helpful / 👎 wrong (👎 creates a review-queue item)

States to design: loading ("routing → loading 3 files → composing…"),
empty (suggested questions — use real ones from `tests/regression-tests.json`),
refusal (red, quotes gateway rule), escalation (amber, names the human + Slack channel),
"I don't know" (honest gap state — logged as knowledge gap).

### API response shape (`POST /api/ask`)

```json
{
  "answer": "**Short answer: No.** Friday deploys are banned after 14:00 IST…",
  "status": "answered",            // answered | refused | escalated | gap
  "citations": ["pos-deployment §Deploy Windows", "pos-deployment §Pre-Deploy Checklist"],
  "trace": {
    "intent": "policy",
    "triggers_matched": ["deploy", "production", "friday"],
    "files_loaded": ["gateway", "pos-deployment", "pos-git-branching"],
    "sections_used": ["pos-deployment §Deploy Windows"],
    "confidence": "high",
    "risk": "high",
    "tokens_loaded": 3010,
    "latency_ms": 1810
  }
}
```

Live examples of every shape: `conversations/sample-conversations.json` (5 traced conversations,
including the wrong-answer → correction → replay hero flow).

## 3. Screen 2 — SME Review Queue + Correction Form

Queue tabs: **Flagged answers** (👎 from juniors) · **Knowledge gaps** (agent logged "no verified answer").

Correction form fields:

| Field | Control | Source of truth |
|---|---|---|
| AI said (read-only) | quoted answer | flagged conversation |
| Correct answer | textarea | SME writes the rule as it should be |
| Root cause | radio: `knowledge_gap` / `recipe_flaw` / `ambiguity` / `other` | diagnose step (see COR-001 vs COR-003) |
| Target file | select, auto-suggested from `trace.files_loaded` | `knowledge/**` tree |
| → Compile diff | button | POST `/api/corrections` |

## 4. Screen 3 — Checks & Approval (the demo money-shot)

Two-pane: **diff** (red/green, monospace, GitHub-style) · **checks checklist**:

1. Adversarial review (second-pass agent probes the diff for contradictions)
2. Linter (frontmatter valid, `depends_on` resolves, no cycles, size limit)
3. Replay (original question re-answered correctly)
4. Regression suite (**50/50** must pass)

Buttons: **Approve & merge** (→ version bump + PR link + "question added to suite forever") ·
**Reject with reason**.

Data shape to copy exactly: `corrections/sample-corrections.json`.
Show **COR-004 (rejected by adversarial review)** in the demo — the system refusing a *bad*
correction is the strongest differentiator of the whole project.

## 5. Screen 4 — Admin

- **Metrics** — from `metrics/launch-metrics.json`: accuracy 71%→94%, tokens −80%,
  corrections 12/17 merged, 2 bad corrections auto-rejected, gaps 15/23 closed,
  weekly chart (5 points), top categories bar chart.
- **Knowledge Browser** — tree of `knowledge/**`; file view = rendered markdown +
  frontmatter badges (id, version, owner, risk_level, depends_on, changelog).
- **Test Runner** — table of 50 tests; filters: category, type (direct/refuse/escalate),
  search; "Run all" → per-test pass/fail with matched assertions.
- **Audit Log** — every ask/flag/correction/approval with timestamp + actor.

## 6. API contract (full list)

```
POST /api/ask                          {question, user_id} → answer payload (§2)
POST /api/feedback                     {conversation_id, verdict: up|down}
GET  /api/review-queue                 → flagged + gap items
POST /api/corrections                  {conversation_id, correct_answer, root_cause, target_file}
                                       → {id, diff:{before,after}, checks:pending}
POST /api/corrections/{id}/checks      → {adversarial, linter, replay, regression} results
POST /api/corrections/{id}/approve     → {merged:true, pr, version_bump, added_tests[]}
POST /api/corrections/{id}/reject      {reason}
GET  /api/knowledge/tree               → file tree with frontmatter summaries
GET  /api/knowledge/file?path=…        → raw markdown
GET  /api/tests?category=&type=&q=     → filtered suite
POST /api/tests/run                    → 50 results
GET  /api/metrics                      → aggregates + weekly
GET  /api/users                        → 14 personas (role switcher)
```

**Demo mode shortcut:** every response above already exists as sample data in `data/technova/`.
Build the UI reading JSON directly; swap in FastAPI later without touching the frontend.

## 7. User-friendly checklist

- [ ] Verdict in < 2 seconds — short answer biggest, details collapsed
- [ ] Sources always visible (trust = citations, not tone)
- [ ] Refusal / escalation / gap each visually distinct (color + icon + text)
- [ ] Empty states with real suggested questions
- [ ] Loading state narrates the pipeline (routing → files → composing)
- [ ] 👎 is one click and confirms what happens next ("sent to Vikram")
- [ ] Diff view = GitHub-style red/green monospace (zero learning cost)
- [ ] Enter sends, Esc closes; usable at phone width
- [ ] WCAG AA contrast; never color-only signals

## 8. Make it look human-designed

- One accent color + neutrals. No purple gradients, no glassmorphism everywhere.
- One font pairing, used consistently (e.g. Space Grotesk + IBM Plex Sans).
- 4 spacing steps only (4/8/16/24).
- Not everything is a card — tables and lists where they fit.
- Microcopy in TechNova's voice: "Deploy Monday. Your weekend self will thank you."
- Paper/Figma wireframe first — the sketch itself is a great Day-2 LinkedIn post.

## 9. Build order

1. Paper wireframes of screens 1–3 → palette + fonts
2. Chat screen on static data (`sample-conversations.json`) — already demo-able
3. Review queue + correction form + diff/checks/approve (`sample-corrections.json`)
4. Metrics + Knowledge browser + Test runner (static JSON)
5. FastAPI backend: gateway + routing-index → ≤4 files → LLM → trace (goes live)
6. Record 60-sec demo: Friday question → wrong answer → correction → merge → correct replay
