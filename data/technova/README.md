# TechNova Second Brain AI — Dataset v1.0

Complete fictional dataset for the "Organizational Second Brain" project
(inspired by Meta Engineering's Organizational Second Brain blog, Sep 2026).

**Company:** TechNova Labs Pvt. Ltd. — 124-person B2B commerce SaaS company, Noida (India).
**Product:** NovaCommerce (checkout, payments, catalog, inventory for 2,400+ Indian retailers).

## What's in here

```
data/technova/
├── company.json                  # Company profile, services, stack, teams, values
├── knowledge/                    # THE SECOND BRAIN — all company facts live here
│   ├── gateway.md                # Safety guardrails, loaded on EVERY query
│   ├── routing-index.json        # Trigger → file mapping (progressive disclosure, ~80% token savings)
│   ├── positions/                # 12 official company stances (policies)
│   │   ├── pos-deployment.md     #   ⭐ contains the COR-001 corrected HARD RULE
│   │   ├── pos-database-choice.md#   ⭐ contains the COR-002 corrected Mongo scope
│   │   ├── pos-api-design.md
│   │   ├── pos-security.md
│   │   ├── pos-incident-management.md
│   │   ├── pos-git-branching.md
│   │   ├── pos-code-review.md
│   │   ├── pos-testing.md
│   │   ├── pos-caching.md
│   │   ├── pos-architecture.md
│   │   ├── pos-performance.md
│   │   └── pos-onboarding.md
│   └── taxonomy/                 # Shared context
│       ├── taxonomy-glossary.md  # Internal jargon
│       ├── taxonomy-org.md       # Teams, owners, escalation matrix
│       └── taxonomy-stack.md     # Approved / trial / banned tech
├── recipes/                      # HOW the agent thinks — ZERO company facts
│   ├── recipe-routing.md         # Select ≤4 files per query
│   ├── recipe-analysis.md        # Answer structure: verdict → rule → why → next step → sources
│   └── recipe-risk-check.md      # Risk matrix: when to refuse/escalate instead of answering
├── personas/users.json           # 14 team members: 5 juniors/interns (ask), 6 SMEs (correct/approve), 2 seniors (correct), 1 admin
├── tests/regression-tests.json   # 50 golden Q&A tests (direct / refuse / escalate), run after every correction
├── conversations/sample-conversations.json  # 5 traced conversations incl. the Friday-deploy hero flow
├── corrections/sample-corrections.json      # 4 correction records: 2 applied, 1 pending, 1 REJECTED by adversarial review
└── metrics/launch-metrics.json   # 5-week dashboard data: accuracy 71% → 94%, tokens −80%
```

## Design principles (from Meta's blog)

1. **Knowledge ≠ code ≠ model.** Facts live in versioned markdown with YAML frontmatter
   (`id`, `triggers`, `depends_on`, `referenced_by`, changelog). Fixable by editing text — no retraining.
2. **Recipes separate reasoning from knowledge.** A recipe flaw and a knowledge gap are
   diagnosed and fixed differently (see COR-003).
3. **Progressive disclosure.** Routing loads ≤4 files per query → ~80% token reduction
   vs stuffing the whole wiki into context.
4. **Human checkpoints.** Juniors ask → AI answers with citations & trace → SMEs correct →
   compiler makes a minimal diff → adversarial review + linter + replay + 50 regression tests →
   SME approves → PR merged → question joins the regression suite forever.
5. **The system can say NO to bad corrections** (see COR-004 — rejected by adversarial review).

## How to use it in the app

- **Backend:** on each query, load `gateway.md` + routing-index → pick files → build prompt
  from recipe-routing + recipe-analysis + selected files → call LLM → store trace.
- **Correction flow:** SME form → diagnose → compile diff → run checks → approval → git commit/PR.
- **Tests:** each regression test = one query; assert `must_contain` / `must_not_contain` /
  expected routed files. Run whole suite on every knowledge change.
