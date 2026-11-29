"""Clients LLM. Aucun SDK : une requête HTTP vers une API compatible OpenAI (OpenRouter, Gemini, Mistral, Ollama...)."""
import json
import os
import re
import time
import urllib.error
import urllib.request


class LLMError(RuntimeError):
    pass


class ChatClient:
    """API compatible OpenAI /chat/completions.
    Variables : ARCHIGUARD_API_KEY (ou OPENROUTER_API_KEY), ARCHIGUARD_MODEL (obligatoire),
    ARCHIGUARD_BASE_URL (défaut : OpenRouter ; pour Ollama local : http://localhost:11434/v1)."""

    def __init__(self, api_key=None, model=None, base_url=None, timeout=60, retries=2):
        self.api_key = api_key or os.environ.get("ARCHIGUARD_API_KEY") or os.environ.get("OPENROUTER_API_KEY") or ""
        self.model = model or os.environ.get("ARCHIGUARD_MODEL", "")
        self.base_url = (base_url or os.environ.get("ARCHIGUARD_BASE_URL") or "https://openrouter.ai/api/v1").rstrip("/")
        self.timeout, self.retries = timeout, retries
        if not self.model:
            raise LLMError("Définis ARCHIGUARD_MODEL (nom du modèle chez ton fournisseur).")
        if not self.api_key and "localhost" not in self.base_url:
            raise LLMError("Définis ARCHIGUARD_API_KEY (ou OPENROUTER_API_KEY).")

    def complete(self, system, user):
        body = json.dumps({"model": self.model, "temperature": 0,
                           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
        req = urllib.request.Request(self.base_url + "/chat/completions", data=body, method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"})
        last = None
        for attempt in range(self.retries + 1):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    return json.load(r)["choices"][0]["message"]["content"]
            except (urllib.error.URLError, KeyError, ValueError, TimeoutError) as e:
                last = e
                time.sleep(1.5 * (attempt + 1))
        raise LLMError(f"appel au modèle impossible : {last}")


def parse_json(text):
    """Extrait le premier objet JSON d'une réponse (le modèle peut entourer de ```)."""
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("pas de JSON dans la réponse")
    return json.loads(m.group(0))
