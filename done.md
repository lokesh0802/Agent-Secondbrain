# Project delivery tracker

Last updated: 2026-12-11 (Asia/Kolkata)

## Scope and source material

Build TechNova Second Brain from the two supplied text briefs. The starting repository contained only a README and license. The referenced original 27-file data pack was not attached. All seeded company policies, examples, and metrics will be explicitly marked as fictional demo material; they are not recovered originals or measured production results.

## Completed

- [x] Inspected repository and both supplied briefs.
- [x] Defined the implementation scope: curated knowledge, deterministic routing, supplemental retrieval, cited answers, expert corrections, validation gates, audit history, and three role-based views.
- [x] Identified contradictory deployment wording. Demo policy uses Mon–Thu 10:00–16:00 IST for normal deployments; Friday–Sunday are blocked. Emergency changes require explicit incident approval.

## In progress

- [ ] Create the knowledge pack, recipes, personas, and 50 regression scenarios.
- [ ] Build FastAPI persistence, access control, routing, retrieval, and answer pipeline.
- [ ] Build correction compilation, structural checks, replay/regression validation, approval, and permanent regression enrichment.
- [ ] Build Next.js chat, senior review, and admin dashboard.
- [ ] Add local startup, configuration, deployment assets, and documentation.
- [ ] Run backend tests, frontend checks/build, and end-to-end smoke checks.

## External delivery items

- Production LLM/provider credentials and hosted database are not supplied. Local demo mode must run without them.
- GitHub publication, hosting setup, production identity provisioning, and a recorded demo require the relevant accounts/environment. Do not report these as deployed or complete without verification.

## Verification log

- Initial state: empty application repository; Node 26 and Python 3.9 available.

## Design decisions and limitations

- Show a concise decision summary, policy evidence, citations, and operational trace. Do not request or expose private model reasoning.
- Keep sample launch figures distinct from live runtime metrics.
- Keep demo login visibly labeled; production mode must disable impersonation and require authenticated access.

## Update after the original data pack was added

The user supplied `TechNova_Complete_Data_Pack`; it is now the source of truth. The earlier plan to reconstruct demo policies was cancelled. Original files remain preserved. The detailed Friday exception is retained; the initial stricter interpretation above is superseded.

### Implemented

- Imported the supplied policies, 14 personas, recipes, sample records and 50 tests.
- Repaired dependency metadata; documented exact changes in `docs/data-audit.md`.
- Implemented FastAPI, SQLite/PostgreSQL storage, demo personas and production bearer authentication.
- Implemented gateway, routing, cited extractive responses, optional Groq synthesis, supplemental lexical retrieval, traces and feedback.
- Implemented correction proposals, diffs, conservative adversarial screening, linter, replay, regression validation, independent owner approval, revision history and regression enrichment.
- Added chat, source viewer, history, expert review and admin screens.
- Added startup instructions and environment configuration.

### Verified so far

- Knowledge linter: 19 documents pass.
- Working regression suite: 50/50 pass in local extractive mode. Four wording mismatches and one escalation expectation were corrected transparently; original pack preserved.

### Still to finish / verify

- Frontend production build and browser interaction checks.
- API integration tests for authorization, approval lifecycle, concurrent changes, persistence and failure paths.
- Review concurrency safeguards around compile/check updates before production use.
- Dashboard audit-log and dependency-graph views; richer review forms for recipe flaws and ambiguity.
- Production deployment assets, CI, and hosted PostgreSQL/provider validation.
- Model-based independent replay judge and vector retrieval are not implemented; local checks are deterministic and retrieval is lexical.
- GitHub PR publication and demo video are not completed. Approved changes are database revisions with exportable patches, not automatic Git commits.

The project is implemented substantially but is not yet fully verified or production-ready. Earlier unchecked checklist items should be read together with this update.

### Latest verification

- API smoke checks passed: health endpoint, Friday routing, denied junior access to admin metrics, and admin regression execution (50/50).
- Next.js compiled successfully, TypeScript checks passed, and all six static pages generated. Final build trace collection was in progress at this checkpoint.
- Frontend production build finished successfully (exit 0): chat, senior, and admin routes generated.

## Unused-file cleanup — 2026-12-11

- Removed `scripts/seed_data.py`.
- Removed `frontend/.next/`.
- Removed `TechNova_Complete_Data_Pack/.DS_Store`.
- Removed `TechNova_Complete_Data_Pack/data/.DS_Store`.
- Removed `tests/ (empty)`.
- Removed `.github/workflows/ (empty)`.
- Removed `.github/ (empty)`.

Preserved application source, original data pack and audit evidence, active data, dependency lockfile, installed dependencies, and runtime database. Kept `scripts/prepare_data.py` to reproduce metadata normalization. Next.js output is generated: run `npm run build` in `frontend` before `npm start`. No application behavior changed.

## Correction compile fix — 2026-12-15

- The compile 422 was caused by submitting the prefilled policy text unchanged. The correct-answer field alone is feedback and does not modify knowledge.
- Added an actionable validation message and an Edit proposal action for saved drafts, with a revision endpoint that clears stale diffs/checks.
- Verified save → informative 422 → revise → compile via API integration smoke test; frontend TypeScript check passed.

## Frontend stale-build diagnosis — 2026-12-15

- The live process on port 3000 is running from `frontend`, but the built assets were older than the added Edit proposal UI. Rebuilt Next.js successfully; the `/senior` bundle now contains Edit proposal.
- Restart the frontend process and reload the page to serve the new bundle. The draft can be edited only by its original proposer; approval requires a different file owner.

## Local demo history reset — 2026-12-15

- Cleared saved questions, corrections, feedback, and audit entries from the local SQLite demo database. There were no approved revisions or added tests. Project source, supplied fixture data, and Git history were retained.

## Persistent guidance banner fix — 2026-12-15

- Selecting a target policy incorrectly put instructional copy into the page error state. The form already has inline guidance, so removed the error assignment and clear stale errors after successful actions.
- Frontend TypeScript check passed.

## Project review guide — 2026-12-15

- Added `docs/PROJECT_GUIDE.md`, a full plain-language description of the current architecture, stack, data flow, roles, API, correction checks, storage, local setup, known limitations, and decisions for the next design review.
- Linked the guide from README. This documentation is based on the current source code and distinguishes implemented behavior from proposed or unverified behavior.
