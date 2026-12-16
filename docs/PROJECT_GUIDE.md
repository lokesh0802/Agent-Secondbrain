# Second Brain: complete project guide

**Status: working local demo, not production-ready.** Last reviewed: 15 December 2026. This document describes the code currently in this repository. It is meant to help you review the design and decide what to change next. Start with the [decision checklist](#decisions-for-your-review) if you want to give direction quickly.

## 1. The idea in plain words

Second Brain is a question-answering application for a software company's engineers. An engineer asks a question such as “Can I deploy on Friday?” The application finds relevant company policy, shows the answer and its source, and lets the engineer flag a bad answer. A senior can propose a correction. The proposal goes through checks and an independent owner's approval before it becomes active.

The example company, **TechNova Labs**, and its product, **NovaCommerce**, are fictional. The supplied data pack is a demo dataset, not real internal company knowledge. “Learning” here means changing reviewable text files and tests. It does **not** retrain model weights or make an AI model permanently remember a conversation.

A useful mental model:

- **Knowledge files** are the company's handbook.
- **Routing** is the librarian finding the right pages.
- **Recipes** are instructions for how to answer and when to stop.
- **The database** stores questions, feedback, draft changes, approvals, and active revisions.
- **The regression suite** is a checklist of questions that should continue to work after a change.

## 2. What a user can do today

| Role | Demo persona examples | Current capabilities |
| --- | --- | --- |
| Engineer | Aditya, Sneha, Rohit, Priya, Faizan | Ask, read cited answers and history, rate or flag an answer. |
| Expert | Neha, Sameer, Divya, Ritika, others | All engineer actions, plus view the review queue and propose, revise, compile, and check corrections. |
| Approver | Experts with `approve` permission | Approve or reject through the API. Approval also requires being the file owner and not the proposal author. |
| Admin | Kunal | Run the suite, see live metrics and supplied sample metrics, browse knowledge, use admin API endpoints. |

These permissions come from [`data/technova/personas/users.json`](../data/technova/personas/users.json). In **demo mode**, anyone using the local interface can switch personas. That is useful for a demo and is not real authentication. In **production mode**, persona switching is disabled and the API expects a bearer token whose SHA-256 digest is mapped to a persona ID. That scheme is basic; enterprise SSO and account lifecycle management are not implemented.

### Screens

- **Ask Second Brain** (`/`): question box, suggested questions, short answer, expandable detail, citations, retrieval trace, feedback controls, and the current persona's question history. Implemented in [`frontend/app/page.tsx`](../frontend/app/page.tsx).
- **Expert review** (`/senior`): flagged or escalated questions, correction form, saved drafts, proposed diff, check results, and approval controls. Implemented in [`frontend/app/senior/page.tsx`](../frontend/app/senior/page.tsx).
- **Overview & knowledge** (`/admin`): live counters, a button to run all tests, a knowledge browser, and historical sample metrics clearly labeled as illustrative. Implemented in [`frontend/app/admin/page.tsx`](../frontend/app/admin/page.tsx).
- Shared navigation, demo persona selector, API helper, and source viewer live in [`frontend/components/workspace.tsx`](../frontend/components/workspace.tsx).

The API protects the underlying actions by role. A hidden or disabled button by itself is not the permission check.

## 3. Architecture at a glance

```text
Browser: Next.js + React + TypeScript, port 3000
        │ HTTP requests
        ▼
FastAPI backend, port 8000
        ├── gateway and routing ──> Markdown knowledge + recipes
        ├── answer composition ──> local policy excerpts OR optional Groq call
        ├── supplemental retrieval ──> local reference Markdown files
        ├── correction checks ──> linter + replay + 50 regression scenarios
        └── SQLAlchemy ──> SQLite locally / configurable PostgreSQL
```

The frontend does not read policy files directly. It calls the backend. The backend loads the checked-in working data from `data/technova/`, overlays any approved revisions stored in the database, and returns JSON. The original user-supplied pack in `TechNova_Complete_Data_Pack/` was preserved as a reference. See [`docs/data-audit.md`](data-audit.md) for changes made to the working copy.

### Why separate the parts?

A company rule can change without changing the answer procedure. Conversely, the answer procedure can change without rewriting every policy. The separation also makes it easier to ask, “Was this a missing policy, poor routing, or an answer-composition problem?”

## 4. Tech stack and why it is here

| Part | Technology | Job in this project |
| --- | --- | --- |
| Web interface | Next.js 15, React 19, TypeScript | Three browser screens and shared UI state. |
| Styling and display | CSS, Lucide icons, `react-markdown`, `remark-gfm` | Layout, icons, and readable Markdown sources. |
| API | FastAPI and Pydantic | HTTP routes, input validation, user roles, response generation. |
| Data access | SQLAlchemy | One storage interface for local SQLite and configured PostgreSQL. |
| Local database | SQLite | Stores runtime activity and approved revisions in `runtime/secondbrain.db`. |
| Hosted database option | PostgreSQL through `psycopg` | Configurable, but not validated against a hosted instance. |
| Knowledge format | Markdown with YAML frontmatter, parsed with PyYAML | Human-readable policies with IDs, owners, versions, risks, and links. |
| Supplemental retrieval | Python lexical search | Finds up to three supporting chunks from local reference files. No embeddings or vector database. |
| Optional language model | Groq HTTP API via `httpx` | Can compose an answer or independently review a proposed diff when configured. The default local mode does not call it. |
| Verification | 50 JSON regression scenarios, deterministic checks, TypeScript build/typecheck | Checks known answer behavior and app compilation. |

Packages and versions are listed in [`requirements.txt`](../requirements.txt) and [`frontend/package.json`](../frontend/package.json).

## 5. Where the data lives

```text
data/technova/
├── company.json                 fictional company profile
├── knowledge/
│   ├── gateway.md               safety, refusal, escalation instructions
│   ├── routing-index.json       keyword triggers and file priority
│   ├── positions/               12 company policy files
│   └── taxonomy/                glossary, organization, approved stack
├── recipes/                     routing, answer, and risk procedures
├── personas/users.json          14 demo people and permissions
├── rag/                         four illustrative supporting references
├── tests/regression-tests.json  50 starting scenarios
├── conversations/               historical fictional example conversations
├── corrections/                 historical fictional example corrections
└── metrics/                     illustrative historical launch figures
```

A position file contains a YAML header followed by Markdown sections. The header identifies its owner, version, risk level, dependencies, and reverse references. A source citation looks like `pos-deployment §Deploy Windows`. The frontend can open that source and show the complete current file.

**Important data distinction:** `conversations/`, `corrections/`, and `metrics/` contain supplied *fictional examples*. Live questions, feedback, tests added by approvals, and audit events live in the database. The admin dashboard labels sample metrics separately. Its `accuracy` field is currently `null`; helpful ratings are not the same as measured answer accuracy.

The detailed deployment policy contains a Friday-before-14:00 exception requiring SRE Lead approval and a written rollback plan. Short descriptions elsewhere in the supplied pack can sound stricter. The policy file is the authoritative demo source, although the answer composer still needs better handling of this nuance; see [limits](#11-current-limits-and-risks).

## 6. How one question is answered

Example: “Can I deploy the checkout service to production on Friday?”

1. The browser sends `POST /api/ask` with the question. Demo mode sends a selected persona header; production mode sends a bearer token.
2. The API checks the user and a simple per-process rate limit (30 questions per minute per persona). It redacts some common secret-shaped strings before using or storing the question.
3. The **gateway** checks for patterns that require refusal or escalation, such as credential requests or destructive production operations.
4. The **router** checks question terms against [`routing-index.json`](../data/technova/knowledge/routing-index.json), sorts matches by configured priority, and selects no more than four knowledge files. The gateway is loaded separately. [`backend/agent.py`](../backend/agent.py) also has hard-coded topic selectors that choose likely sections; routing is therefore only partly data-driven.
5. The backend reads selected Markdown sections and builds cited evidence. If no relevant coverage exists, it returns a `gap` instead of pretending to know a company rule. Some known gap topics are explicitly recognized in code.
6. In default `extractive` mode, it formats selected policy excerpts into the answer. In optional `groq` mode, it asks a hosted model to compose a shorter answer and checks that its citation strings belong to the selected evidence. If the provider fails, it falls back to excerpts with a warning.
7. The API stores the question, answer, status, sources, and an **operational trace** in the database. The trace lists files, recipes, estimated context tokens, and elapsed time. It is not hidden model reasoning. `tokens_loaded` is a character-count estimate divided by four, not a provider bill.
8. The browser displays the answer. The engineer can mark it helpful, flag it wrong, or request an expert. A flag makes the question appear in the expert queue.

Typical statuses are `answered`, `refused`, `escalated`, and `gap`. A high risk label in the trace does not automatically mean the answer status is `escalated`; the actual gateway and special-case checks decide that. This distinction needs more work before the tool can be relied on for real operational decisions.

### What “RAG” means in this implementation

The core policy lookup is **curated file routing**, not vector RAG. Supplemental retrieval looks through `data/technova/rag/` only when the question includes a configured trigger such as `runbook` or `RFC`. It splits those reference files into word-based chunks, ranks them by matching terms, and returns up to three. These references are labeled supplementary and should not override a policy. There are no embeddings, FAISS, Chroma, or pgvector in the current implementation.

## 7. How a correction works

The correction process is in [`backend/flywheel.py`](../backend/flywheel.py). The expert screen submits an existing question ID, a written correct answer, a target file, the full proposed replacement **body** of that file, and phrases to check during replay.

```text
Flag answer → expert proposes edited file → compile diff → run checks
    → independent owner approves → database revision becomes active
    → new regression scenario is saved
```

### The stages in simple language

**Draft.** An expert chooses a file and writes what the corrected file should say. The “Correct answer” field records feedback; it does not edit the policy. The **Proposed policy body** field is the actual content to change. The screen currently preloads the entire existing file body, so an expert must make a small edit inside it. Replacing it with a one-line answer removes all other rules and is intentionally blocked by checks.

**Compile.** The backend compares the proposed body to the current body. If nothing changed, it returns HTTP 422. Otherwise, it bumps the patch version in the YAML header, adds a changelog entry, and creates a unified diff. Compilation does not make the new policy active.

**Checks.** The backend evaluates the candidate as a temporary overlay:

1. **Linter:** checks metadata, valid references, cycles, file-size budget, and routing links. It does not decide if the policy is sensible.
2. **Adversarial screen:** in default mode, conservative patterns look for credential sharing, bypass language, or removal of protected rules. This is deterministic screening, not a second AI reviewer. With Groq enabled, a separate diff-only model review is attempted.
3. **Replay:** asks the original question against the candidate and checks required phrases, forbidden phrases, selected files, and status.
4. **Regression:** re-asks every existing test question against the candidate. The original working suite has 50 scenarios. Each approved change adds another scenario.

If any check fails, the correction status becomes `failed`, and approval is blocked. An expert can revise the saved proposal; revision clears its old diff and check results so it must be compiled and checked again.

**Approval.** The approver must have `approve` permission, must not be the author, and must match the target file's named owner. The backend confirms the checked knowledge and test suite are still current. It then stores the revised file as an active database revision and records a new test in one database transaction. The old checked-in Markdown is still present on disk; the application reads the database revision over it. An authenticated endpoint can export the patch, but no Git commit or pull request is created automatically.

**Reject.** An approver can reject a draft with a reason through the API. The expert screen currently has no visible reject control.

### Why the recent onboarding correction failed

The proposed body replaced most of the onboarding policy with a short sentence. The linter accepted the file's structure, but the adversarial check found that an access rule was removed. Replay could not find the required phrase, and three regression scenarios failed. A safe proposal keeps the original body and adds or changes only the intended policy text. The diff should show a narrow edit, not dozens of deleted lines.

### Scope caveat

A correction currently targets one file globally. There is no first-class repo, service, team, or environment scope on a correction, so the concern raised in the LinkedIn comments is valid. The policy can contain scope in prose, but the application does not enforce that scope during routing or validation yet.

## 8. Database, history, and versioning

[`backend/db.py`](../backend/db.py) uses a `records` table for typed JSON records such as `question`, `feedback`, `correction`, `audit`, `test_run`, `revision`, and an added `test`. A separate row coordinates serialized approval transactions. Each record has an ID, actor, timestamp, type, and payload.

The source Markdown files are versioned in the repository. When a correction is approved, its **runtime revision** is stored in the database and takes precedence. This makes the demo immediately show the new answer, but it also means **backing up only Git is not enough** once approvals happen. A patch can be exported to publish the revision into Git manually. The system does not yet have an automatic database-to-Git synchronization or a recovery tool for reapplying revisions.

The user's recent request to clear local app history deleted saved questions, corrections, feedback, and audit entries at that time. New use of the app creates new records again. It did not rewrite Git history or delete the supplied sample fixtures.

## 9. API map

The complete interactive API description is available at `http://localhost:8000/docs` when the backend runs.

| API | Purpose | Who can use it |
| --- | --- | --- |
| `GET /healthz`, `GET /readyz` | Process and database/data readiness | Public health checks |
| `GET /api/config`, `GET /api/me`, `GET /api/users` | Mode and current identity; demo persona list | Config public; others authenticated |
| `POST /api/ask`, `GET /api/history` | Ask and see own saved questions | Users with `ask`; authenticated history |
| `POST /api/feedback` | Rate or flag an answer | Authenticated user with access to that question |
| `GET /api/review-queue` | Flagged, gap, and escalation items | Expert with `correct` |
| `POST /api/review-queue/{id}/resolve` | Record a human resolution | User with `approve` |
| `GET /api/corrections`, `POST /api/corrections` | List and propose changes | Expert with `correct` |
| `POST /api/corrections/{id}/revise` | Edit own saved proposal | Original author with `correct` |
| `POST /api/corrections/{id}/compile` | Build reviewable diff | Expert with `correct` |
| `POST /api/corrections/{id}/checks` | Run the validation gates | Expert with `correct` |
| `POST /api/corrections/{id}/approve` | Activate a checked revision | Independent file owner with `approve` |
| `POST /api/corrections/{id}/reject` | Reject with reason | User with `approve` |
| `GET /api/corrections/{id}/patch` | Export diff for Git | Expert with `correct` |
| `GET /api/knowledge/tree`, `/graph`, `/file` | Browse policies and their links | Authenticated |
| `GET /api/tests`, `POST /api/tests/run` | Inspect and run the suite | Admin |
| `GET /api/metrics`, `/audit`, `/examples` | Live counters, audit events, fictional fixtures | Metrics/audit admin; examples authenticated |

There are also a few unlisted alias routes (`/ask`, `/correct`, etc.) kept for the original project guide's API shape.

## 10. Running and checking it locally

Requirements: Python 3.9+ and Node.js 20.9+. From the repository root:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/uvicorn backend.main:app --reload --port 8000
```

In a second terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open `http://localhost:3000`. The backend is at `http://localhost:8000`. The frontend defaults to that API address unless `NEXT_PUBLIC_API_URL` is set. CORS allows `http://localhost:3000` by default.

Useful checks:

```sh
cd frontend && npm run typecheck && npm run build
```

The admin persona can run the 50-scenario suite from the browser. The project has passed that suite in local extractive mode and has passed previous frontend build and API smoke checks. These are historical checks; run them again after changing code or policy. The `test:e2e` script names Playwright, but there is currently no committed browser test suite.

Settings in [`.env.example`](../.env.example):

- `APP_MODE=demo` enables persona switching. `production` requires bearer-token hashes.
- `DATABASE_URL` points at SQLite locally; PostgreSQL can be configured.
- `CORS_ORIGINS` controls browser origins allowed by the backend.
- `LLM_MODE=extractive` uses local policy excerpts; `groq` uses the hosted provider for eligible answers and review.
- `GROQ_API_KEY` and `GROQ_MODEL` configure that provider.
- `API_TOKEN_HASHES` maps SHA-256 token digests to persona IDs in production mode.

## 11. Current limits and risks

These are important when deciding what to build next:

1. **Answer quality is uneven.** The local mode often displays policy excerpts rather than a concise answer to the exact question. “Why” and “Next step” are frequently generic. The Friday example can omit its pre-14:00 exception in the short answer. Citation strings are checked for membership in selected evidence, but individual factual claims are not independently verified against exact lines.
2. **Routing is partly hard-coded.** The JSON index chooses files, while Python regex selectors choose many sections. Adding a new policy or phrasing may require code changes. There is no general semantic understanding of novel questions.
3. **Risk handling is incomplete.** Some high-risk matched policies still produce an `answered` status. The current patterns are examples, not a complete security or operational decision system.
4. **Correction editing is easy to misuse.** The expert edits the *entire* Markdown body in a large textarea. Accidentally replacing it removes other sections. Checks can block many destructive changes, but a focused section editor or patch editor would be safer and easier.
5. **Checks have clear limits.** The linter checks structure. The local adversarial screen catches selected patterns. Replay and regression are literal normalized text checks. Their 50/50 result does not establish broad correctness or guarantee no future regression. There is no independent model judge for replay.
6. **Proposals have no enforced scope.** Repo, service, environment, and effective dates are not modeled as approval constraints. A file change can affect all users who route to it.
7. **The UI is incomplete.** The expert page supports a narrow knowledge-gap form; root-cause selection, disagreement resolution, reject action, and readable per-test failures need fuller UI. The admin API has audit and graph data, but the admin page does not yet show a dedicated audit-log or graph view.
8. **Deployment is not verified.** Hosted PostgreSQL, Groq, production authentication, and browser end-to-end flows need validation. The app has no CI workflow or deployed URL in this repository.
9. **Runtime revisions need publication and backup.** Approval writes to the database, not to Git. There is no automatic PR creation, merge, backup, or restore workflow.
10. **Supplemental retrieval is lexical.** The four references are illustrative. There is no vector index, embeddings, real runbook ingestion, or source freshness monitoring.
11. **Demo security is deliberately weak.** Anyone reaching demo mode can choose any persona. The production bearer-token mode is minimal and needs a real identity provider, token management, rate limits shared across workers, and a security review before real company use.
12. **Sample claims are fictional.** The launch metrics and historical correction records in the data pack are examples; they are not measured results from this running app.

## 12. Decisions for your review

You can review the project by answering any of these in plain language; no coding terminology is needed:

1. **Main goal:** Is this mainly a portfolio demo, an internal prototype for a real company, or something you want to deploy for real users?
2. **Answer style:** Should it quote exact policy passages, give a short conversational answer with citations, or show both? What should it do when a policy has an exception?
3. **Trust boundary:** Which questions must always be sent to a human? Is “high risk” a warning, or should it block an answer entirely?
4. **Correction experience:** Should experts edit a single section or sentence, while the app builds the full file diff? Should a senior choose `knowledge gap`, `routing/recipe issue`, or `disagreement` explicitly?
5. **Scope:** Must each rule declare which repos, services, environments, teams, and dates it applies to? What happens when two rules overlap?
6. **Approvals:** Does every policy need its named owner, or should two experts approve some categories? How should expert disagreement be recorded and resolved?
7. **Source of truth:** Should approved corrections land as GitHub pull requests and become active only after merge, or should the database remain authoritative?
8. **Retrieval:** Do you want real runbooks/RFCs and vector search, or is keyword search sufficient for the first demo?
9. **Measurement:** What would prove success to you: fewer repeated questions, faster onboarding, verified citation accuracy, expert time saved, or something else?
10. **Demo story:** Which end-to-end example should a recruiter see first? A Friday release question, a wrong answer being corrected, an escalation, or a bad proposal being rejected?

For a high-impact next step, I would prioritize **a safe correction editor and more faithful answer composition**, then test the full approval journey in a browser. The current app's most visible problems are the difficult full-body editing form and answers that can hide an important exception in a policy.
