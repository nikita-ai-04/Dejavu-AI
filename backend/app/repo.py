import uuid, httpx
from dataclasses import dataclass
from datetime import datetime, timezone
from cryptography.fernet import Fernet
DEFAULTS = {"similarity_threshold": 0.85, "ttl_hours": 24, "model": "gpt-4o-mini"}
@dataclass
class User: id: str; token: str = ""
class MemoryRepo:  # tests / local experiments
    def __init__(self): self.logs, self.settings, self.keys = [], {}, {}
    def insert_log(self, u, row): self.logs.append({"id": str(uuid.uuid4()), "user_id": u.id, "created_at": datetime.now(timezone.utc).isoformat(), **row})
    def fetch_logs(self, u, limit=5000): return [l for l in reversed(self.logs) if l["user_id"] == u.id][:limit]
    def get_settings(self, u): return {**DEFAULTS, **self.settings.get(u.id, {})}
    def save_settings(self, u, s): self.settings[u.id] = {**self.get_settings(u), **s}
    def get_api_key(self, u): return self.keys.get(u.id)
    def set_api_key(self, u, k): self.keys[u.id] = k
class SupabaseRepo:  # PostgREST; user JWT => RLS applies. Service key only touches encrypted keys.
    def __init__(self, cfg):
        self.cfg, self.url, self.f = cfg, cfg.supabase_url.rstrip("/") + "/rest/v1", Fernet(cfg.secrets_key.encode())
    def _req(self, m, path, u, svc=False, **kw):
        k = self.cfg.supabase_service_key if svc else self.cfg.supabase_anon_key
        h = {"apikey": k, "Authorization": f"Bearer {k if svc else u.token}", "Content-Type": "application/json", "Prefer": "resolution=merge-duplicates,return=representation"}
        r = httpx.request(m, f"{self.url}/{path}", headers=h, timeout=10, **kw); r.raise_for_status(); return r.json() if r.content else None
    def insert_log(self, u, row): self._req("POST", "request_logs", u, json={**row, "user_id": u.id})
    def fetch_logs(self, u, limit=5000): return self._req("GET", "request_logs", u, params={"select": "*", "order": "created_at.desc", "limit": limit})
    def get_settings(self, u):
        r = self._req("GET", "user_settings", u, params={"user_id": f"eq.{u.id}"}); return {**DEFAULTS, **{k: v for k, v in (r[0] if r else {}).items() if k != "user_id"}}
    def save_settings(self, u, s): self._req("POST", "user_settings", u, params={"on_conflict": "user_id"}, json={**self.get_settings(u), **s, "user_id": u.id})
    def get_api_key(self, u):
        r = self._req("GET", "user_secrets", u, svc=True, params={"user_id": f"eq.{u.id}"}); return self.f.decrypt(r[0]["openai_key_enc"].encode()).decode() if r else None
    def set_api_key(self, u, k): self._req("POST", "user_secrets", u, svc=True, params={"on_conflict": "user_id"}, json={"user_id": u.id, "openai_key_enc": self.f.encrypt(k.encode()).decode()})
