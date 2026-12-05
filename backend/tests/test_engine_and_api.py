import hashlib, math, re, time, pytest
from fastapi.testclient import TestClient
from app.auth import current_user
from app.cache import CacheEngine
from app.config import Config
from app.llm import LLMError
from app.main import create_app
from app.repo import MemoryRepo, User
from app.vector_store import VectorStore
class FakeEmbedder:
    def embed(self, t):
        v = [0.0] * 512
        for w in re.findall(r"[a-z0-9]+", t.lower()): v[int(hashlib.md5(w.encode()).hexdigest(), 16) % 512] += 1
        n = math.sqrt(sum(x * x for x in v)) or 1; return [x / n for x in v]
class FakeLLM:
    def __init__(self): self.calls = 0; self.fail = False
    def __call__(self, key, model, prompt, timeout=30):
        if self.fail: raise LLMError("OpenAI request failed: Timeout")
        self.calls += 1; return {"text": f"answer:{prompt}", "prompt_tokens": 10, "completion_tokens": 20}
@pytest.fixture
def env():
    llm = FakeLLM(); repo = MemoryRepo(); eng = CacheEngine(FakeEmbedder(), VectorStore(), llm)
    app = create_app(Config(), repo, eng); who = {"u": User("alice")}; app.dependency_overrides[current_user] = lambda: who["u"]
    repo.set_api_key(who["u"], "sk-" + "x" * 30); return TestClient(app), llm, repo, who
Q = "what is the capital of france"
def test_miss_then_hit_without_llm_call(env):
    c, llm, *_ = env
    a = c.post("/api/v1/prompt", json={"prompt": Q}).json(); b = c.post("/api/v1/prompt", json={"prompt": Q}).json()
    assert a["status"] == "miss" and a["llm_called"] and b["status"] == "hit" and not b["llm_called"] and llm.calls == 1 and b["response"] == a["response"]
def test_similar_hits_dissimilar_misses(env):
    c, llm, *_ = env; c.post("/api/v1/prompt", json={"prompt": Q})
    assert c.post("/api/v1/prompt", json={"prompt": Q + " please"}).json()["status"] == "hit"
    assert c.post("/api/v1/prompt", json={"prompt": "how do i bake sourdough bread"}).json()["status"] == "miss" and llm.calls == 2
def test_threshold_is_configurable(env):
    c, *_ = env; c.post("/api/v1/prompt", json={"prompt": Q}); c.put("/api/v1/settings", json={"similarity_threshold": 1.0})
    assert c.post("/api/v1/prompt", json={"prompt": Q + " please"}).json()["status"] == "miss"
def test_ttl_expiry(env):
    c, llm, *_ = env; c.post("/api/v1/prompt", json={"prompt": Q}); col = c.app.state.engine.store.col
    i = col.get()["ids"][0]; col.update(ids=[i], metadatas=[{**col.get(ids=[i])["metadatas"][0], "expires_at": time.time() - 1}])
    assert c.post("/api/v1/prompt", json={"prompt": Q}).json()["status"] == "miss" and llm.calls == 2
def test_user_isolation(env):
    c, llm, repo, who = env; c.post("/api/v1/prompt", json={"prompt": Q}); who["u"] = User("bob"); repo.set_api_key(who["u"], "sk-" + "y" * 30)
    assert c.post("/api/v1/prompt", json={"prompt": Q}).json()["status"] == "miss" and c.get("/api/v1/cache").json()["total"] == 1
def test_validation_and_errors(env):
    c, llm, repo, who = env
    assert c.post("/api/v1/prompt", json={"prompt": ""}).status_code == 422 and c.put("/api/v1/settings", json={"similarity_threshold": 5}).status_code == 422
    assert c.put("/api/v1/settings", json={"api_key": "not-a-key-but-long-enough"}).status_code == 422
    llm.fail = True; assert c.post("/api/v1/prompt", json={"prompt": "x y z"}).status_code == 502
    assert c.get("/api/v1/logs?status=error").json()["total"] == 1
    who["u"] = User("nokey"); assert c.post("/api/v1/prompt", json={"prompt": "hi there"}).status_code == 400
def test_stats_delete_and_secret_never_returned(env):
    c, *_ = env; c.post("/api/v1/prompt", json={"prompt": Q}); c.post("/api/v1/prompt", json={"prompt": Q})
    s = c.get("/api/v1/stats").json(); assert (s["total"], s["hits"], s["misses"], s["hit_rate"], s["api_calls_avoided"]) == (2, 1, 1, 50.0, 1) and s["cost_saved_usd"] > 0
    assert "sk-" not in c.get("/api/v1/settings").text and c.get("/api/v1/settings").json()["has_api_key"]
    eid = c.get("/api/v1/cache").json()["items"][0]["id"]; assert c.delete(f"/api/v1/cache/{eid}").status_code == 204 and c.delete(f"/api/v1/cache/{eid}").status_code == 404
    assert c.get("/health").json()["status"] == "ok" and c.get("/api/v1/performance").json()["series"]
def test_requires_auth():
    assert TestClient(create_app(Config(), MemoryRepo(), CacheEngine(FakeEmbedder(), VectorStore(), FakeLLM()))).get("/api/v1/stats").status_code == 401
