import time, uuid, chromadb
class VectorStore:
    def __init__(self, path: str | None = None):
        if path:
            self.col = chromadb.PersistentClient(path=path).get_or_create_collection("dejavu", metadata={"hnsw:space": "cosine"})
        else:
            self.col = chromadb.EphemeralClient().get_or_create_collection(f"t{uuid.uuid4().hex}", metadata={"hnsw:space": "cosine"})
    def nearest(self, uid, emb):
        r = self.col.query(query_embeddings=[emb], n_results=1, where={"user_id": uid}, include=["documents", "metadatas", "distances"])
        if not r["ids"][0]: return None
        return {"id": r["ids"][0][0], "prompt": r["documents"][0][0], "similarity": round(1 - r["distances"][0][0], 4), **r["metadatas"][0][0]}
    def add(self, uid, emb, prompt, response, model, ttl_hours, pt, ct, cost):
        now = time.time(); i = uuid.uuid4().hex
        self.col.add(ids=[i], embeddings=[emb], documents=[prompt], metadatas=[{
            "user_id": uid, "response": response, "model": model, "created_at": now,
            "expires_at": now + ttl_hours * 3600 if ttl_hours else 0, "prompt_tokens": pt, "completion_tokens": ct, "cost_usd": cost}])
        return i
    def list(self, uid, q="", page=1, size=20):
        r = self.col.get(where={"user_id": uid}, include=["documents", "metadatas"])
        rows = [{"id": i, "prompt": d, **m} for i, d, m in zip(r["ids"], r["documents"], r["metadatas"])]
        if q: rows = [x for x in rows if q.lower() in (x["prompt"] + x["response"]).lower()]
        rows.sort(key=lambda x: -x["created_at"])
        return {"total": len(rows), "items": rows[(page - 1) * size: page * size]}
    def delete(self, uid, i):
        if not self.col.get(ids=[i], where={"user_id": uid})["ids"]: return False
        self.col.delete(ids=[i]); return True
    def clear(self, uid): self.col.delete(where={"user_id": uid})
    def count(self): return self.col.count()
