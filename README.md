# DejaVu-AI — Ask once. Remember intelligently.
Semantic caching for LLM calls: each prompt is embedded locally (`all-MiniLM-L6-v2`), searched in ChromaDB per user, and answered from cache when cosine similarity ≥ your threshold; otherwise OpenAI is called and the answer is cached.

## Architecture
`backend/app`: `main.py` (REST routes) · `cache.py` (engine) · `embeddings.py` · `vector_store.py` (ChromaDB) · `llm.py` (OpenAI, cost table) · `repo.py` (Supabase PostgREST, user JWT so RLS applies) · `analytics.py` · `auth.py` (Supabase JWT, HS256 or JWKS) · `config.py`.
`frontend/`: Next.js 14 app router, Tailwind, Recharts. `supabase/migrations/001_init.sql`: tables + RLS.
OpenAI keys are write-only: Fernet-encrypted in `user_secrets` (no RLS policies; only the backend service key reads it) and never returned by any endpoint.
Analytics come only from stored `request_logs`. Cost figures are estimates (token usage × price table in `llm.py`; verify prices).

## Setup
1. Create a Supabase project; run `supabase/migrations/001_init.sql` in the SQL editor. Auth > Providers: enable Email.
2. Backend: `cd backend && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && cp .env.example .env` (fill it) `&& uvicorn app.main:app_factory --factory --reload`. Health: `GET /health`.
3. Frontend: `cd frontend && npm install && cp .env.example .env.local` (fill it) `&& npm run dev`. Register, then add your OpenAI key under Settings.
4. Tests: `cd backend && pytest` (fake embedder/LLM; no network).

## API (Bearer Supabase token, except /health)
`GET /health` · `POST /api/v1/prompt` · `GET /api/v1/cache?q&page&size` · `DELETE /api/v1/cache[/{id}]` · `GET /api/v1/logs?q&status&sort&order&page&size` · `GET /api/v1/logs/{id}` · `GET /api/v1/stats` · `GET /api/v1/performance?bucket=day|hour` · `GET|PUT /api/v1/settings` · `POST /api/v1/benchmark`

## Deployment
Backend: any container host (persist `CHROMA_PATH` on a volume; first start downloads the model). Set `CORS_ORIGINS` to the frontend origin. Frontend: Vercel/Node with the three `NEXT_PUBLIC_*` vars. Never expose the service key or `SECRETS_KEY` to the frontend.
