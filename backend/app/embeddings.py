class Embedder:
    """all-MiniLM-L6-v2, run locally; normalised so cosine == dot product."""
    def __init__(self): self._m = None
    def embed(self, text: str) -> list[float]:
        if self._m is None:
            from sentence_transformers import SentenceTransformer
            self._m = SentenceTransformer("all-MiniLM-L6-v2")
        return self._m.encode(text, normalize_embeddings=True).tolist()
