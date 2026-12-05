
# DejaVu-AI — Ask once. Remember intelligently.

**A semantic caching platform for AI applications.**

DejaVu-AI reduces repeated LLM requests by understanding the meaning of prompts and reusing previously stored responses when a sufficiently similar request appears.

Instead of processing every request from scratch, the system generates local embeddings, searches a vector database, and returns a cached response when the similarity score meets the configured threshold.

---

## ✨ Features

- **Semantic Caching:** Finds similar prompts using vector embeddings rather than exact text matching.
- **Local Embeddings:** Uses the `all-MiniLM-L6-v2` sentence-transformer model.
- **Similarity Threshold:** Controls how closely prompts must match to reuse a cached response.
- **Cache Management:** Explore, inspect, search, and delete cached entries.
- **Request Logging:** View request status, similarity scores, latency, and errors.
- **Performance Analytics:** Track cache hits, misses, latency, and estimated savings.
- **Configurable Cache TTL:** Set how long cached responses remain available.
- **Demo Mode:** Explore the application's caching workflow using a local mock response provider, without an external API key.
- **Optional LLM Integration:** OpenAI integration is included in the backend and can be configured with an API key.
- **Supabase Integration:** Includes a Supabase repository implementation and JWT verification code.

## ⚙️ How It Works

1. A user submits a prompt.
2. The backend converts the prompt into a vector embedding.
3. ChromaDB searches for the nearest matching cached prompt.
4. The similarity score is compared with the configured threshold.
5. If a suitable match exists, the cached response is returned.
6. Otherwise, the configured response provider processes the request and the result is stored in the cache.

This approach helps reduce redundant processing for repeated or semantically similar prompts.

## 🏗️ Architecture

| Component | Technology |
|---|---|
| Frontend | Next.js, React, Tailwind CSS |
| Backend | Python, FastAPI |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) |
| Vector Database | ChromaDB |
| Repository Layer | MemoryRepo, SupabaseRepo |
| Authentication | Local demo authentication, Supabase JWT verification |
| LLM Integration | Mock provider, optional OpenAI API |
| Testing | Pytest |

### Architecture Flow

```text
                 User
                  |
                  v
           Next.js Frontend
                  |
                  v
            FastAPI Backend
                  |
                  v
          Prompt Embedding
                  |
                  v
               ChromaDB
                  |
                  v
           Similarity Search
                  |
             +----+----+
             |         |
          Cache Hit  Cache Miss
             |         |
             v         v
        Cached      LLM Provider
        Response    (Mock/OpenAI)
             |         |
             |         v
             |     Store Result
             |         |
             +----+----+
                  |
                  v
             Return Result
                  |
                  v
                User
```

## 📸 Application Screenshots

### 1. Dashboard Overview

Monitor total requests, cache hits, misses, hit rate, API calls avoided, and recent activity.

![DejaVu-AI Dashboard](docs/screenshots/overview.png)

### 2. Playground

Submit prompts and observe semantic cache hits, similarity scores, response times, and generated responses.

![DejaVu-AI Playground](docs/screenshots/playground.png)

### 3. Cache Explorer

Explore stored prompts, associated models, creation times, and cache expiration details.

![DejaVu-AI Cache Explorer](docs/screenshots/cache-explorer.png)

### 4. Request Logs

Inspect individual requests, including cache status, similarity scores, latency, timestamps, and errors.

![DejaVu-AI Request Logs](docs/screenshots/request-logs.png)

### 5. Performance Analytics

Visualize cache hit rates, request volume, and cached versus uncached latency.

![DejaVu-AI Performance](docs/screenshots/performance.png)

## 📂 Project Structure

```text
DejaVu-AI/
│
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
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── lib/
│   └── .env.example
│
├── supabase/
│   └── migrations/
│
├── docs/
│   └── screenshots/
│       ├── overview.png
│       ├── playground.png
│       ├── cache-explorer.png
│       ├── request-logs.png
│       └── performance.png
│
├── .gitignore
└── README.md
```

## 🚀 Running Locally

### Prerequisites

- Python 3.11+
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/nikita-ai-04/Dejavu-AI.git
cd Dejavu-AI
```

### 2. Set Up the Backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a local `.env` file using `.env.example` and configure the required settings.

Start the backend:

```bash
python -m uvicorn app.main:app_factory --factory --reload --host 127.0.0.1 --port 8000
```

Backend health check:

`http://127.0.0.1:8000/health`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 3. Set Up the Frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create `.env.local` using `.env.example` and configure the required frontend environment variables.

Start the frontend:

```bash
npm run dev
```

Open the application:

`http://localhost:3000`

## 🔑 Demo Mode and API Configuration

DejaVu-AI currently uses a local mock response provider by default. This allows users to explore the semantic caching workflow without purchasing API credits or configuring an external LLM API key.

The backend also includes an optional OpenAI integration for real LLM requests. Live external API execution requires a valid API key and an account with available credits.

**Implementation notes:**

- The default application uses `MemoryRepo` for application logs and settings. Its data is temporary and stored in memory.
- `SupabaseRepo` is implemented as an optional persistence adapter but is not selected by the current default application factory.
- Supabase JWT verification code is included in the backend. Local authentication can be enabled for development.
- Mock mode uses simulated responses and zero-cost mock pricing. Estimated savings in mock mode are not actual monetary savings from OpenAI API usage.
- Do not commit private API keys, service-role keys, or environment files.

## 🔌 API Overview

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend health check |
| POST | `/api/v1/prompt` | Submit a prompt |
| GET | `/api/v1/cache` | Retrieve cached entries |
| DELETE | `/api/v1/cache` | Clear cached entries |
| DELETE | `/api/v1/cache/{entry_id}` | Delete a cache entry |
| GET | `/api/v1/logs` | Retrieve request logs |
| GET | `/api/v1/logs/{log_id}` | Retrieve an individual request |
| GET | `/api/v1/stats` | View cache statistics |
| GET | `/api/v1/performance` | View performance metrics |
| GET | `/api/v1/settings` | Retrieve settings |
| PUT | `/api/v1/settings` | Update settings |
| POST | `/api/v1/benchmark` | Run a cache benchmark |

## 🧪 Testing

The backend includes automated tests covering:

- Cache misses and subsequent hits
- Similarity matching and dissimilar prompts
- Configurable similarity thresholds
- Cache expiration (TTL)
- User isolation
- Input validation and error handling
- Statistics and API-key protection
- Authentication requirements

Run the backend tests:

```bash
cd backend
pytest
```

**Current test result:** 8 tests passed.

## 🎯 Project Purpose

This project explores how semantic caching can improve the efficiency of LLM-powered applications by reducing redundant processing, lowering potential API usage, and improving response times for repeated or semantically similar prompts.

It demonstrates the practical application of vector embeddings, similarity search, backend API development, caching strategies, and performance monitoring in AI-powered systems.

---

**DejaVu-AI — Ask once. Remember intelligently.**
