# DejaVu-AI — Ask once. Remember intelligently.

**A semantic caching platform for AI applications.**

DejaVu-AI reduces repeated LLM requests by understanding the meaning of prompts and reusing previously stored responses when a sufficiently similar request appears.

Instead of processing every request from scratch, the system generates local embeddings, searches a vector database, and returns a cached response when the similarity score meets the configured threshold.

## Features

- **Semantic caching:** Finds similar prompts using vector embeddings rather than exact text matching.
- **Local embeddings:** Uses the `all-MiniLM-L6-v2` sentence-transformer model.
- **Similarity threshold:** Controls how closely prompts must match to reuse a cached response.
- **Cache management:** Explore, inspect, search, and delete cached entries.
- **Request logging:** View request status, similarity scores, latency, and errors.
- **Performance analytics:** Track cache hits, misses, latency, and estimated savings.
- **Configurable cache TTL:** Set how long cached responses remain available.
- **Demo mode:** Explore the application's caching workflow using a local mock response provider, without an external API key.
- **Optional LLM integration:** OpenAI integration is included in the backend and can be configured later with an API key.

## How It Works

1. A user submits a prompt.
2. The backend converts the prompt into a vector embedding.
3. ChromaDB searches for the nearest matching cached prompt.
4. The similarity score is compared with the configured threshold.
5. If a suitable match exists, the cached response is returned.
6. Otherwise, the configured response provider processes the request and the result is stored in the cache.

## Architecture

- **Frontend:** Next.js 14, React, Tailwind CSS, Recharts
- **Backend:** Python, FastAPI
- **Embeddings:** Sentence Transformers (`all-MiniLM-L6-v2`)
- **Vector database:** ChromaDB
- **Database integration:** Supabase PostgreSQL
- **Authentication:** Supabase Auth
- **LLM integration:** OpenAI API (optional)

## Project Structure

```text
DejaVu-AI/
├── backend/
│   ├── app/
│   │   ├── analytics.py
│   │   ├── auth.py
│   │   ├── cache.py
│   │   ├── config.py
│   │   ├── embeddings.py
│   │   ├── llm.py
│   │   ├── main.py
│   │   ├── repo.py
│   │   └── vector_store.py
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── app/
│   ├── components/
│   └── lib/
├── supabase/
│   └── migrations/
└── README.md
```

## Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/nikita-ai-04/Dejavu-AI.git
cd Dejavu-AI
```

### 2. Set up the backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create your local environment file from `.env.example` and configure the required settings.

Start the backend:

```bash
python -m uvicorn app.main:app_factory --factory --reload --host 127.0.0.1 --port 8000
```

Backend health check: `http://127.0.0.1:8000/health`

### 3. Set up the frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create `.env.local` using `.env.example` and configure the frontend environment variables.

Start the frontend:

```bash
npm run dev
```

Open `http://localhost:3000` in your browser.

## Demo Mode and API Keys

DejaVu-AI includes a local mock response provider so the core semantic caching workflow can be explored without purchasing API credits or configuring an external LLM API key.

The OpenAI integration is available as an optional backend component for future use. Live external API execution requires a valid API key and an account with available credits.

## API Overview

| Endpoint | Description |
|---|---|
| `GET /health` | Backend health check |
| `POST /api/v1/prompt` | Submit a prompt |
| `GET /api/v1/cache` | Retrieve cached entries |
| `DELETE /api/v1/cache` | Clear cached entries |
| `GET /api/v1/logs` | Retrieve request logs |
| `GET /api/v1/stats` | View cache statistics |
| `GET /api/v1/performance` | View performance metrics |
| `GET /api/v1/settings` | Retrieve settings |
| `PUT /api/v1/settings` | Update settings |
| `POST /api/v1/benchmark` | Run a cache benchmark |

## Testing

Backend tests can be run with:

```bash
cd backend
pytest
```

## Project Purpose

This project explores how semantic caching can improve the efficiency of LLM-powered applications by reducing redundant processing, lowering potential API usage, and improving response times for repeated or similar prompts.

---

**DejaVu-AI — Ask once. Remember intelligently.**
