"""API REST (FastAPI) : POST /reviews, GET /reviews/{id}, GET /controls.
Sécurité : clé d'API obligatoire (en-tête X-API-Key, comparaison en temps constant, refus si aucune clé configurée),
taille d'entrée bornée, limitation de débit par clé. Installation : pip install -r requirements-api.txt"""
import hmac
import os
import time
import uuid
from collections import defaultdict, deque

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from . import sarif
from .agents import review
from .kb import load_controls
from .report import render
from .security import AuditLog

MAX_CHARS = 200_000
MAX_STORED = 200


class ReviewRequest(BaseModel):
    text: str = Field(..., min_length=10, max_length=MAX_CHARS, description="Description de l'architecture (Markdown)")
    name: str = Field("architecture.md", max_length=120)
    mode: str = Field("offline", pattern="^(offline|llm)$")


def create_app(api_keys=None, llm_factory=None, rate_limit=30):
    keys = [k for k in (api_keys if api_keys is not None else os.environ.get("ARCHIGUARD_API_KEYS", "").split(",")) if k.strip()]
    app = FastAPI(title="archi-guard API", version=sarif.VERSION,
                  description="Revue d'architecture sécurité assistée par IA. L'architecte garde la décision.")
    store, hits = {}, defaultdict(deque)

    def auth(x_api_key: str = Header(default="")):
        if not keys or not any(hmac.compare_digest(x_api_key.encode(), k.strip().encode()) for k in keys):
            raise HTTPException(401, "clé d'API invalide ou absente")
        q = hits[x_api_key]
        now = time.monotonic()
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= rate_limit:
            raise HTTPException(429, "trop de requêtes")
        q.append(now)
        return x_api_key

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/controls", dependencies=[Depends(auth)])
    def controls():
        return [{"id": c.id, "title": c.title, "refs": c.refs} for c in load_controls()]

    @app.post("/reviews", status_code=201, dependencies=[Depends(auth)])
    def create_review(req: ReviewRequest):
        llm = None
        if req.mode == "llm":
            if llm_factory is None:
                raise HTTPException(503, "mode llm non configuré sur ce serveur")
            llm = llm_factory()
        audit = AuditLog()
        result = review(req.text, llm, audit=audit)
        rid = uuid.uuid4().hex[:12]
        store[rid] = (result, req)
        while len(store) > MAX_STORED:  # mémoire bornée : on oublie les plus anciennes
            store.pop(next(iter(store)))
        return {"id": rid, **_summary(result)}

    def _get(rid):
        if rid not in store:
            raise HTTPException(404, "revue introuvable")
        return store[rid]

    @app.get("/reviews/{rid}", dependencies=[Depends(auth)])
    def get_review(rid: str):
        result, _ = _get(rid)
        return {"id": rid, **_summary(result), "findings": [
            {"id": f.control.id, "title": f.control.title, "status": f.status, "evidence": f.evidence,
             "rationale": f.rationale, "confidence": f.confidence} for f in result["findings"]],
            "trace": result["trace"], "audit_chain_valid": AuditLog.verify(result["audit"])}

    @app.get("/reviews/{rid}/report", dependencies=[Depends(auth)])
    def get_report(rid: str, format: str = Query("md", pattern="^(md|sarif)$")):
        result, req = _get(rid)
        if format == "sarif":
            return PlainTextResponse(sarif.dumps(result, req.name, req.text), media_type="application/sarif+json")
        return PlainTextResponse(render(result, title=f"Revue d'architecture — {req.name}"), media_type="text/markdown")

    return app


def _summary(result):
    f = result["findings"]
    return {"mode": result["mode"], "counts": {k: sum(1 for x in f if x.status == k) for k in ("covered", "partial", "gap", "unspecified")},
            "injections_detected": len(result["security"]["injections"])}


def app_from_env():
    def factory():
        from .llm import ChatClient
        return ChatClient()
    return create_app(llm_factory=factory)
