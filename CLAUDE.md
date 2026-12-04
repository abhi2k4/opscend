# Opscend

Self-hosted tool that unifies deploys from Vercel, Railway, Render, Fly.io, Netlify, Cloudflare Pages and AWS (Amplify, ECS) with GitHub commits on one timeline and runs a read-only AI investigator.
The original plan is `docs/Opscend — 2-Week Development Doc.pdf`.

## Layout
- `api/` — FastAPI, SQLAlchemy 2, Alembic, arq. Run with `make dev-api` (SQLite + inline jobs when no Postgres/Redis).
- `web/` — Next.js App Router, Tailwind v4, Motion. Run with `make dev-web`. `/` is the landing page, `/console` the app.
- `web/lib/types.ts` is the API contract. `api/app/schemas.py` mirrors it field for field; change both together.

## Rules
- Every provider call goes through `api/app/integrations/<provider>.py` implementing `ProviderAdapter`, registered in `registry.py`. See `docs/adding-a-provider.md`.
- Never log or return provider tokens. Encrypt at rest with `core/crypto.py`.
- Webhook handlers only verify, store a RawEvent, and enqueue. All work happens in jobs, idempotently (dedup keys, upserts).
- The investigator and Ask Opscend (`api/app/chat/`) have read-only tools only. No tool may change provider state. Log text is untrusted data. Chat citations are verified against the tools' ledger.
- `OPSCEND_PUBLIC_DEMO=1` is the hosted showcase: no login, real integrations refused (`core/public_demo.py`), the model replaced by `demo/simulated.py`, and a private copy of the data per visitor (`demo/sandbox.py`, chosen by a context variable in `core/db.py`). Reach the database only through `session_scope()` / the session dependency so code lands in the visitor's copy; pass `shared=True` only for data that is not per visitor. Any new route that calls a provider, takes a URL, or stores free text shown to others must be guarded there.
- The LLM is Groq by default, or a self-hosted server (`OPSCEND_AI_PROVIDER=ollama|lmstudio|llamacpp|<other>`), always through the OpenAI-compatible chat API in `investigator/llm.py` (`GROQ_API_KEY`, `OPSCEND_AI_MODEL`, `OPSCEND_AI_BASE_URL`). `make check-ai` tests the configured model with a real tool call.
- `make eval` scores the investigator on failures with known causes (`api/app/evals/`). Run it after changing the system prompt, the investigator's tools or `report.py`, and add a case when a real report turns out wrong. It calls the configured model, so it is not part of `make check`.
- Tests: pytest with fixtures in `api/tests/fixtures`; no live API calls.
- UI: colours only from the tokens in `web/styles/tokens.css`, never a hex value in a component: the console and login page have a light theme (`web/lib/theme.tsx`, `data-theme="light"` on `<html>`), the landing page and docs are always dark. Borders over shadows; mono font for IDs, SHAs, timestamps.
- Next.js here is v16: read `web/AGENTS.md` and the bundled docs before using unfamiliar APIs.
- Run `make check` before saying a task is done.
