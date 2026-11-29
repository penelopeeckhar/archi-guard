"""Recherche hybride : BM25 (lexical) + embeddings (sémantique), fusionnés par Reciprocal Rank Fusion.
Les embeddings viennent d'une API compatible OpenAI (/embeddings) : OpenAI, Gemini (endpoint compatible), Ollama, etc.
Si l'API échoue, on retombe sur BM25 seul et on le signale dans le rapport."""
import json
import math
import os
import urllib.error
import urllib.request

from .llm import LLMError


class EmbeddingClient:
    """Variables : ARCHIGUARD_EMBED_MODEL (obligatoire), ARCHIGUARD_EMBED_API_KEY, ARCHIGUARD_EMBED_BASE_URL.
    Par défaut, la clé et l'URL du client de chat sont réutilisées."""

    def __init__(self, model=None, api_key=None, base_url=None, timeout=60):
        self.model = model or os.environ.get("ARCHIGUARD_EMBED_MODEL", "")
        self.api_key = (api_key or os.environ.get("ARCHIGUARD_EMBED_API_KEY") or os.environ.get("ARCHIGUARD_API_KEY")
                        or os.environ.get("OPENROUTER_API_KEY") or "")
        self.base_url = (base_url or os.environ.get("ARCHIGUARD_EMBED_BASE_URL") or os.environ.get("ARCHIGUARD_BASE_URL")
                         or "https://openrouter.ai/api/v1").rstrip("/")
        self.timeout = timeout
        if not self.model:
            raise LLMError("Définis ARCHIGUARD_EMBED_MODEL (modèle d'embeddings) pour utiliser --embeddings.")
        if not self.api_key and "localhost" not in self.base_url:
            raise LLMError("Définis ARCHIGUARD_EMBED_API_KEY (ou ARCHIGUARD_API_KEY).")

    def embed(self, texts):
        out = []
        for i in range(0, len(texts), 64):
            batch = texts[i:i + 64]
            body = json.dumps({"model": self.model, "input": batch}).encode()
            req = urllib.request.Request(self.base_url + "/embeddings", data=body, method="POST",
                                         headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    data = json.loads(r.read().decode("utf-8"))
                vecs = [d["embedding"] for d in sorted(data["data"], key=lambda d: d.get("index", 0))]
            except (urllib.error.URLError, KeyError, ValueError, TimeoutError) as e:
                raise LLMError(f"Appel embeddings impossible : {e}") from e
            if len(vecs) != len(batch):
                raise LLMError("Réponse embeddings incohérente (nombre de vecteurs).")
            out += vecs
        return out


def cosine(a, b):
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


class HybridRetriever:
    """Même interface que BM25 (.top(query, k)) ; fusion RRF des classements lexical et sémantique."""

    def __init__(self, docs, bm25, embedder, rrf_k=60, min_cos=0.2):
        self.bm25, self.embedder, self.rrf_k, self.min_cos = bm25, embedder, rrf_k, min_cos
        self.doc_vecs = embedder.embed(docs) if docs else []
        self.qcache = {}
        self.dense_ok = True

    def prime(self, queries):
        """Un seul appel réseau pour toutes les requêtes (contrôles)."""
        todo = [q for q in dict.fromkeys(queries) if q not in self.qcache]
        if todo:
            for q, v in zip(todo, self.embedder.embed(todo)):
                self.qcache[q] = v

    def _dense(self, query, k):
        if not self.dense_ok or not self.doc_vecs:
            return []
        try:
            if query not in self.qcache:
                self.qcache[query] = self.embedder.embed([query])[0]
        except LLMError:
            self.dense_ok = False
            return []
        qv = self.qcache[query]
        sims = [(cosine(qv, v), i) for i, v in enumerate(self.doc_vecs)]
        return [i for s, i in sorted(sims, reverse=True)[:k] if s >= self.min_cos]

    def top(self, query, k=3):
        lex = self.bm25.top(query, k * 2)
        den = self._dense(query, k * 2)
        score = {}
        for ranking in (lex, den):
            for r, i in enumerate(ranking):
                score[i] = score.get(i, 0.0) + 1.0 / (self.rrf_k + r + 1)
        return sorted(score, key=lambda i: -score[i])[:k]
