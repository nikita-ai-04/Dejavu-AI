
import time

from . import llm


class MissingKey(Exception):
    pass


class CacheEngine:
    def __init__(self, embedder, store, complete=llm.complete):
        self.embedder = embedder
        self.store = store
        self.complete = complete

    def ask(
        self,
        uid,
        prompt,
        *,
        threshold,
        ttl_hours,
        model,
        api_key,
        timeout=30,
    ):
        t0 = time.perf_counter()

        # Generate prompt embedding
        emb = self.embedder.embed(prompt)
        t1 = time.perf_counter()

        # Search semantic cache
        near = self.store.nearest(uid, emb)
        t2 = time.perf_counter()

        # Remove expired entries
        if near and near["expires_at"] and near["expires_at"] < time.time():
            self.store.delete(uid, near["id"])
            near = None

        sim = near["similarity"] if near else None

        timings = {
            "embed_ms": (t1 - t0) * 1e3,
            "search_ms": (t2 - t1) * 1e3,
            "llm_ms": 0.0,
        }

        # CACHE HIT
        if near and sim >= threshold:
            return {
                "status": "hit",
                "response": near["response"],
                "similarity": sim,
                "latency_ms": (time.perf_counter() - t0) * 1e3,
                "llm_called": False,
                "model": near["model"],
                "matched_prompt": near["prompt"],
                "matched_entry_id": near["id"],
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "cost_usd": 0.0,
                "saved_usd": near["cost_usd"],
                "timings": timings,
            }

        # API KEY REQUIRED ONLY FOR REAL PROVIDERS
        if not llm.MOCK_MODE and not api_key:
            raise MissingKey(
                "Add your OpenAI API key in Settings first."
            )

        # Generate response
        t3 = time.perf_counter()

        out = self.complete(
            api_key,
            model,
            prompt,
            timeout,
        )

        timings["llm_ms"] = (time.perf_counter() - t3) * 1e3

        # Use an accurate provider label
        active_model = "mock-model" if llm.MOCK_MODE else model

        # Calculate cost
        response_cost = llm.cost(
            active_model,
            out["prompt_tokens"],
            out["completion_tokens"],
        )

        # Store response in semantic cache
        self.store.add(
            uid,
            emb,
            prompt,
            out["text"],
            active_model,
            ttl_hours,
            out["prompt_tokens"],
            out["completion_tokens"],
            response_cost,
        )

        return {
            "status": "miss",
            "response": out["text"],
            "similarity": sim,
            "latency_ms": (time.perf_counter() - t0) * 1e3,
            "llm_called": True,
            "model": active_model,
            "matched_prompt": near["prompt"] if near else None,
            "matched_entry_id": None,
            "prompt_tokens": out["prompt_tokens"],
            "completion_tokens": out["completion_tokens"],
            "cost_usd": response_cost,
            "saved_usd": 0.0,
            "timings": timings,
        }
