"""Base de références (contrôles) + recherche BM25 locale (le « R » de RAG, sans dépendance)."""
import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

KB_PATH = Path(__file__).with_name("controls.json")
_WORD = re.compile(r"[a-zàâçéèêëîïôûùüÿœ0-9]+", re.I)
_STOP = set("le la les un une des de du et en à au aux pour par sur dans est sont que qui the a an of to and or in on is are".split())


def tokenize(text):
    return [w for w in (m.group(0).lower() for m in _WORD.finditer(text)) if w not in _STOP and len(w) > 1]


@dataclass
class Control:
    id: str
    title: str
    refs: list
    requirement: str
    applies_if: str
    patterns: list
    question: str
    alternatives: list = field(default_factory=list)
    red_flags: list = field(default_factory=list)

    def applies_to(self, text):
        return not self.applies_if or re.search(r"(?<!\w)(?:" + self.applies_if + ")", text, re.I) is not None

    @property
    def query(self):
        return f"{self.title} {self.requirement} {self.question}"


def load_controls(path=KB_PATH):
    return [Control(**c) for c in json.loads(Path(path).read_text(encoding="utf-8"))]


class BM25:
    """Okapi BM25 sur une liste de documents (ici : les phrases de l'architecture)."""

    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs = [tokenize(d) for d in docs]
        self.k1, self.b = k1, b
        self.avg = (sum(len(d) for d in self.docs) / len(self.docs)) if self.docs else 0.0
        df = Counter(t for d in self.docs for t in set(d))
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query):
        q = tokenize(query)
        out = []
        for d in self.docs:
            tf = Counter(d)
            s = 0.0
            for t in q:
                if t in tf:
                    s += self.idf.get(t, 0.0) * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * len(d) / (self.avg or 1)))
            out.append(s)
        return out

    def top(self, query, k=3):
        sc = self.scores(query)
        idx = sorted(range(len(sc)), key=lambda i: -sc[i])[:k]
        return [i for i in idx if sc[i] > 0]
