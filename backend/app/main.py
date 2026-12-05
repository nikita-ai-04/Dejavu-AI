import time, uuid
from typing import Literal, Optional
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from . import analytics, llm
from .auth import current_user
from .cache import CacheEngine, MissingKey
from .config import Config
from .embeddings import Embedder
from .repo import MemoryRepo, SupabaseRepo, User
from .vector_store import VectorStore
class PromptIn(BaseModel): prompt: str = Field(min_length=1, max_length=8000)
class SettingsIn(BaseModel):
    similarity_threshold: Optional[float] = Field(None, ge=0.5, le=1.0)
    ttl_hours: Optional[int] = Field(None, ge=0, le=8760)
    model: Optional[Literal["gpt-4o-mini", "gpt-4o", "gpt-4.1-mini"]] = None
    api_key: Optional[str] = Field(None, min_length=20, max_length=300, pattern=r"^sk-")
class BenchIn(BaseModel): prompts: list[str] = Field(min_length=2, max_length=30)
def create_app(cfg=None, repo=None, engine=None) -> FastAPI:
    cfg = cfg or Config(); app = FastAPI(title="DejaVu-AI"); app.state.cfg = cfg
    app.state.repo = repo or MemoryRepo(); app.state.engine = engine or CacheEngine(Embedder(), VectorStore(cfg.chroma_path))
    app.add_middleware(CORSMiddleware, allow_origins=cfg.cors_origins.split(","), allow_methods=["*"], allow_headers=["*"])
    R = lambda r: r.app.state.repo; E = lambda r: r.app.state.engine
    @app.get("/health")
    def health(r: Request): return {"status": "ok", "cache_entries": E(r).store.count()}
    @app.post("/api/v1/prompt")
    def prompt(body: PromptIn, r: Request, u: User = Depends(current_user)):
        s, repo = R(r).get_settings(u), R(r); key = repo.get_api_key(u)
        base = {"model": s["model"], "llm_called": False, "similarity": None, "latency_ms": 0, "cost_usd": 0, "saved_usd": 0, "prompt_tokens": 0, "completion_tokens": 0}
        t0 = time.perf_counter()
        try:
            out = E(r).ask(u.id, body.prompt, threshold=s["similarity_threshold"], ttl_hours=s["ttl_hours"], model=s["model"], api_key=key, timeout=cfg.llm_timeout)
        except MissingKey as e: raise HTTPException(400, str(e))
        except llm.LLMError as e:
            repo.insert_log(u, {**base, "prompt": body.prompt, "status": "error", "error": str(e), "latency_ms": (time.perf_counter() - t0) * 1e3}); raise HTTPException(502, str(e))
        repo.insert_log(u, {**{k: out[k] for k in base}, "prompt": body.prompt, "status": out["status"], "matched_entry_id": out["matched_entry_id"]})
        return out
    @app.get("/api/v1/cache")
    def cache_list(r: Request, q: str = "", page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), u: User = Depends(current_user)): return E(r).store.list(u.id, q, page, size)
    @app.delete("/api/v1/cache/{entry_id}", status_code=204)
    def cache_del(entry_id: str, r: Request, u: User = Depends(current_user)):
        if not E(r).store.delete(u.id, entry_id): raise HTTPException(404, "Cache entry not found")
    @app.delete("/api/v1/cache", status_code=204)
    def cache_clear(r: Request, u: User = Depends(current_user)): E(r).store.clear(u.id)
    @app.get("/api/v1/logs")
    def logs(r: Request, q: str = "", status: Literal["", "hit", "miss", "error"] = "", sort: Literal["created_at", "latency_ms", "similarity"] = "created_at",
             order: Literal["asc", "desc"] = "desc", page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), u: User = Depends(current_user)):
        return analytics.filter_logs(R(r).fetch_logs(u), q, status, sort, order, page, size)
    @app.get("/api/v1/logs/{log_id}")
    def log_one(log_id: str, r: Request, u: User = Depends(current_user)):
        m = [l for l in R(r).fetch_logs(u) if l["id"] == log_id]
        if not m: raise HTTPException(404, "Request not found")
        return m[0]
    @app.get("/api/v1/stats")
    def stats(r: Request, u: User = Depends(current_user)): return analytics.stats(R(r).fetch_logs(u))
    @app.get("/api/v1/performance")
    def perf(r: Request, bucket: Literal["day", "hour"] = "day", u: User = Depends(current_user)):
        l = R(r).fetch_logs(u); return {"summary": analytics.stats(l) | {"recent": []}, "series": analytics.timeseries(l, bucket)}
    @app.get("/api/v1/settings")
    def get_settings(r: Request, u: User = Depends(current_user)): return {**R(r).get_settings(u), "has_api_key": bool(R(r).get_api_key(u)), "models": llm.MODELS}
    @app.put("/api/v1/settings")
    def put_settings(b: SettingsIn, r: Request, u: User = Depends(current_user)):
        d = b.model_dump(exclude_none=True); k = d.pop("api_key", None)
        if d: R(r).save_settings(u, d)
        if k: R(r).set_api_key(u, k)
        return get_settings(r, u)
    @app.post("/api/v1/benchmark")
    def bench(b: BenchIn, r: Request, u: User = Depends(current_user)):
        s, key, ns = R(r).get_settings(u), R(r).get_api_key(u), "bench:" + uuid.uuid4().hex
        if not key: raise HTTPException(400, "Add your OpenAI API key in Settings first.")
        base, cached = [], []
        try:
            for p in b.prompts:
                t = time.perf_counter(); o = E(r).complete(key, s["model"], p, cfg.llm_timeout)
                base.append({"ms": (time.perf_counter() - t) * 1e3, "cost": llm.cost(s["model"], o["prompt_tokens"], o["completion_tokens"])})
                cached.append(E(r).ask(ns, p, threshold=s["similarity_threshold"], ttl_hours=0, model=s["model"], api_key=key, timeout=cfg.llm_timeout))
        except llm.LLMError as e: raise HTTPException(502, str(e))
        finally: E(r).store.clear(ns)
        n = len(b.prompts); calls = sum(c["llm_called"] for c in cached); bc = sum(x["cost"] for x in base); cc = sum(c["cost_usd"] for c in cached)
        return {"prompts": n, "uncached": {"llm_calls": n, "avg_latency_ms": sum(x["ms"] for x in base) / n, "cost_usd": bc},
                "cached": {"llm_calls": calls, "avg_latency_ms": sum(c["latency_ms"] for c in cached) / n, "cost_usd": cc, "hit_rate": (n - calls) / n * 100}, "cost_saved_usd": bc - cc}
    return app
def app_factory(): return create_app()
