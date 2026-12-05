
import hashlib
import math
import re
import time

import pytest
from fastapi.testclient import TestClient

from app.auth import current_user
from app.cache import CacheEngine
from app.config import Config
from app.llm import LLMError
from app.main import create_app
from app.repo import MemoryRepo, User
from app.vector_store import VectorStore


class FakeEmbedder:
    def embed(self, text):
        vector = [0.0] * 512

        for word in re.findall(r"[a-z0-9]+", text.lower()):
            index = int(hashlib.md5(word.encode()).hexdigest(), 16) % 512
            vector[index] += 1

        norm = math.sqrt(sum(value * value for value in vector)) or 1
        return [value / norm for value in vector]


class FakeLLM:
    def __init__(self):
        self.calls = 0
        self.fail = False

    def __call__(self, key, model, prompt, timeout=30):
        if self.fail:
            raise LLMError("OpenAI request failed: Timeout")

        self.calls += 1

        return {
            "text": f"answer:{prompt}",
            "prompt_tokens": 10,
            "completion_tokens": 20,
        }


@pytest.fixture
def env():
    fake_llm = FakeLLM()
    repo = MemoryRepo()

    engine = CacheEngine(
        FakeEmbedder(),
        VectorStore(),
        fake_llm,
    )

    app = create_app(Config(), repo, engine)

    current = {"user": User("alice")}

    app.dependency_overrides[current_user] = lambda: current["user"]

    repo.set_api_key(
        current["user"],
        "sk-" + "x" * 30,
    )

    return TestClient(app), fake_llm, repo, current


Q = "what is the capital of france"


def test_miss_then_hit_without_llm_call(env):
    client, fake_llm, *_ = env

    first = client.post(
        "/api/v1/prompt",
        json={"prompt": Q},
    ).json()

    second = client.post(
        "/api/v1/prompt",
        json={"prompt": Q},
    ).json()

    assert first["status"] == "miss"
    assert first["llm_called"]

    assert second["status"] == "hit"
    assert not second["llm_called"]

    assert fake_llm.calls == 1
    assert second["response"] == first["response"]


def test_similar_hits_dissimilar_misses(env):
    client, fake_llm, *_ = env

    client.post("/api/v1/prompt", json={"prompt": Q})

    similar = client.post(
        "/api/v1/prompt",
        json={"prompt": Q + " please"},
    ).json()

    different = client.post(
        "/api/v1/prompt",
        json={"prompt": "how do i bake sourdough bread"},
    ).json()

    assert similar["status"] == "hit"
    assert different["status"] == "miss"
    assert fake_llm.calls == 2


def test_threshold_is_configurable(env):
    client, *_ = env

    client.post("/api/v1/prompt", json={"prompt": Q})

    client.put(
        "/api/v1/settings",
        json={"similarity_threshold": 1.0},
    )

    result = client.post(
        "/api/v1/prompt",
        json={"prompt": Q + " please"},
    ).json()

    assert result["status"] == "miss"


def test_ttl_expiry(env):
    client, fake_llm, *_ = env

    client.post("/api/v1/prompt", json={"prompt": Q})

    collection = client.app.state.engine.store.col
    entry_id = collection.get()["ids"][0]

    metadata = collection.get(ids=[entry_id])["metadatas"][0]

    collection.update(
        ids=[entry_id],
        metadatas=[
            {
                **metadata,
                "expires_at": time.time() - 1,
            }
        ],
    )

    result = client.post(
        "/api/v1/prompt",
        json={"prompt": Q},
    ).json()

    assert result["status"] == "miss"
    assert fake_llm.calls == 2


def test_user_isolation(env):
    client, _, repo, current = env

    client.post("/api/v1/prompt", json={"prompt": Q})

    current["user"] = User("bob")

    repo.set_api_key(
        current["user"],
        "sk-" + "y" * 30,
    )

    result = client.post(
        "/api/v1/prompt",
        json={"prompt": Q},
    ).json()

    assert result["status"] == "miss"
    assert client.get("/api/v1/cache").json()["total"] == 1


def test_validation_and_errors(env):
    client, fake_llm, _, current = env

    assert client.post(
        "/api/v1/prompt",
        json={"prompt": ""},
    ).status_code == 422

    assert client.put(
        "/api/v1/settings",
        json={"similarity_threshold": 5},
    ).status_code == 422

    assert client.put(
        "/api/v1/settings",
        json={"api_key": "not-a-key-but-long-enough"},
    ).status_code == 422

    fake_llm.fail = True

    failed = client.post(
        "/api/v1/prompt",
        json={"prompt": "x y z"},
    )

    assert failed.status_code == 502
    assert client.get("/api/v1/logs?status=error").json()["total"] == 1

    # Local mock mode does not require an external API key.
    fake_llm.fail = False
    current["user"] = User("nokey")

    result = client.post(
        "/api/v1/prompt",
        json={"prompt": "hi there"},
    )

    assert result.status_code == 200
    assert result.json()["status"] == "miss"


def test_stats_delete_and_secret_never_returned(env):
    client, *_ = env

    client.post("/api/v1/prompt", json={"prompt": Q})
    client.post("/api/v1/prompt", json={"prompt": Q})

    stats = client.get("/api/v1/stats").json()

    assert (
        stats["total"],
        stats["hits"],
        stats["misses"],
        stats["hit_rate"],
        stats["api_calls_avoided"],
    ) == (2, 1, 1, 50.0, 1)

    # Mock mode has no real API cost or monetary savings.
    assert stats["cost_saved_usd"] == 0
    assert stats["cost_spent_usd"] == 0

    settings = client.get("/api/v1/settings")

    assert "sk-" not in settings.text
    assert settings.json()["has_api_key"]

    entry_id = client.get("/api/v1/cache").json()["items"][0]["id"]

    assert client.delete(
        f"/api/v1/cache/{entry_id}"
    ).status_code == 204

    assert client.delete(
        f"/api/v1/cache/{entry_id}"
    ).status_code == 404

    assert client.get("/health").json()["status"] == "ok"

    assert client.get(
        "/api/v1/performance"
    ).json()["series"]


def test_requires_auth():
    app = create_app(
        Config(),
        MemoryRepo(),
        CacheEngine(
            FakeEmbedder(),
            VectorStore(),
            FakeLLM(),
        ),
    )

    client = TestClient(app)

    assert client.get("/api/v1/stats").status_code == 401
