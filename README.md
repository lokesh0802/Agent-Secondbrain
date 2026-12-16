# TechNova Second Brain

An engineering knowledge assistant with cited policy answers, a review workflow, and a regression gate. Uses the supplied fictional TechNova data pack; the original remains in `TechNova_Complete_Data_Pack`.

## Run locally

Python 3.9+ and Node 20.9+ required.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/uvicorn backend.main:app --reload --port 8000
```

In another terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open http://localhost:3000. API documentation: http://localhost:8000/docs.

Demo mode runs without keys and deliberately allows persona switching. Select an expert to review flagged answers, or Kunal Verma for the admin dashboard. Never expose demo mode as a private production service.

## Workflow

Ask a question, flag its answer, switch to an expert, select the flagged question and propose an edited policy body. Compile the diff, run checks, then switch to the independent file owner to approve. Approval activates a database-backed revision and permanently adds the replay scenario to the suite. Export `/api/corrections/{id}/patch` with authentication to publish the change to Git. The app does not automatically create GitHub PRs.

SQLite is the default local store. `DATABASE_URL=postgresql+psycopg://...` selects PostgreSQL. Runtime revisions are authoritative overlays over the checked-in files. Back up the database as well as the repository.

For hosted generation set `LLM_MODE=groq` and `GROQ_API_KEY`. Local mode uses deterministic policy excerpts and conservative diff screening; it does not simulate an LLM or independent model judge. Supplemental references use bounded lexical retrieval. All example launch metrics are labeled separately from live activity.

Production requires `APP_MODE=production`, explicit `CORS_ORIGINS`, and `API_TOKEN_HASHES`, a JSON mapping of SHA-256 bearer-token digests to persona IDs. Provision strong random tokens securely. Production disables the persona switcher. Hosted provider and PostgreSQL integrations still require live environment validation.

See [done.md](done.md) for status and outstanding delivery work.

For a complete plain-language explanation of the architecture, screens, data, API, correction flow, and current limits, read [the project guide](docs/PROJECT_GUIDE.md).
