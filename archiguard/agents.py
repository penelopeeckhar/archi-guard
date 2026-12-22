"""Les agents : Extracteur -> Juge de conformité -> Challenger -> Rapporteur.
Chaque agent a un mode hors ligne (règles) et un mode LLM. Le LLM n'a jamais le dernier mot :
ses citations sont vérifiées dans le texte et toute décision reste humaine."""
import re
import time
from dataclasses import dataclass, field

from .kb import BM25, Control, load_controls
from .llm import parse_json
from .security import UNTRUSTED_RULE, AuditLog, neutralise, prompt_version, redact, scan_injection, wrap_untrusted

COVERED, PARTIAL, GAP, UNSPEC = "covered", "partial", "gap", "unspecified"
LABEL = {COVERED: "Couvert", PARTIAL: "Partiel", GAP: "Lacune déclarée", UNSPEC: "Non précisé"}
RANK = {GAP: 0, PARTIAL: 1, UNSPEC: 2, COVERED: 3}
_NEG = re.compile(r"\b(pas de|pas d'|aucun|aucune|sans|non |n'est pas|ne sont pas|absence|no |not |without|manque)", re.I)
_ENFORCE = re.compile(r"(refus|interdit|bloqu|exige|obligatoire|impos|rejett|empêche|empeche)", re.I)


# ---------------------------------------------------------------- entrée
@dataclass
class Flow:
    source: str
    dest: str
    protocol: str = ""
    encrypted: str = ""
    authenticated: str = ""
    data: str = ""

    def as_sentence(self):
        return (f"Flux {self.source} vers {self.dest} : {self.protocol}, chiffré : {self.encrypted}, "
                f"authentifié : {self.authenticated}. {self.data}").strip()


@dataclass
class Architecture:
    text: str
    sentences: list
    flows: list


def _yes(v):
    return v.strip().lower() in {"oui", "yes", "y", "true", "✓", "x"}


def _no(v):
    return v.strip().lower() in {"non", "no", "n", "false", "✗", "-"}


def parse_architecture(text):
    flows, prose = [], []
    header = None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            low = [c.lower() for c in cells]
            if any(c in ("source", "src") for c in low) and any("dest" in c for c in low):
                header = low
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            if header:
                row = dict(zip(header, cells))
                get = lambda *ks: next((row[k] for k in header if any(k.startswith(x) for x in ks)), "")
                flows.append(Flow(get("source", "src"), get("dest"), get("proto"), get("chiffr", "encr"), get("authent"), get("donn", "data")))
            continue
        header = None
        if s.startswith("#") or not s:
            continue
        prose.append(re.sub(r"^[-*•]\s*", "", s))
    sentences = []
    for p in prose:
        sentences += [x.strip() for x in re.split(r"(?<=[.!?;])\s+", p) if len(x.strip()) > 3]
    sentences += [f.as_sentence() for f in flows]
    return Architecture(text=text, sentences=sentences, flows=flows)


# ---------------------------------------------------------------- matrice de flux
def flow_findings(flows):
    out = []
    for f in flows:
        name = f"{f.source} → {f.dest}"
        notes = []
        if _no(f.encrypted) or re.search(r"\b(http|ftp|telnet)\b(?!s)", f.protocol, re.I) and not _yes(f.encrypted):
            notes.append(("Élevé", "flux non chiffré"))
        elif not f.encrypted.strip():
            notes.append(("Moyen", "chiffrement non précisé"))
        if _no(f.authenticated):
            notes.append(("Moyen", "flux non authentifié"))
        elif not f.authenticated.strip():
            notes.append(("Faible", "authentification non précisée"))
        out.append((f, name, notes))
    return out


# ---------------------------------------------------------------- juge de conformité
@dataclass
class Finding:
    control: Control
    status: str
    evidence: str = ""
    rationale: str = ""
    confidence: str = "basse"
    verified: bool = True
    candidates: list = field(default_factory=list)


def _norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def _rx(alts):
    # frontière à gauche : « sca » ne doit pas matcher dans « cascade » ; pas de frontière à droite (radicaux : « chiffr »)
    return re.compile(r"(?<!\w)(?:" + "|".join(alts) + ")", re.I)


def _is_flow(sentence):
    return sentence.startswith("Flux ")


def judge_offline(control, arch, bm25):
    cands = [arch.sentences[i] for i in bm25.top(control.query, 3)]
    # 1) anti-patterns déclarés (ex. « rôle envoyé par le navigateur », « MD5 », « HTTP »)
    if control.red_flags:
        rx = _rx(control.red_flags)
        for s in arch.sentences:
            if not _is_flow(s) and rx.search(s):
                return Finding(control, GAP, s, "Le texte décrit une pratique contraire à l'exigence.", "moyenne", True, cands)
    # 2) preuves : on retient la phrase qui satisfait le plus de groupes d'éléments attendus
    group_rx = [_rx(g) for g in control.patterns]
    best, best_groups, all_groups = None, set(), set()
    for s in arch.sentences:
        g = {i for i, rx in enumerate(group_rx) if rx.search(s)}
        all_groups |= g
        if len(g) > len(best_groups):
            best, best_groups = s, g
    if best is None:
        return Finding(control, UNSPEC, "", "Le texte ne mentionne pas ce point.", "basse", True, cands)
    # 3) absence déclarée : négation juste avant l'élément trouvé (« pas de MFA »), sauf formulation positive (« refuse sans MFA »)
    if not _ENFORCE.search(best):
        for gi in best_groups:
            m = group_rx[gi].search(best)
            before = best[max(0, m.start() - 40):m.start()]
            if _NEG.search(before) and not _NEG.match(m.group(0)):
                return Finding(control, GAP, best, "Le texte décrit une absence ou une limite sur ce point.", "basse", True, cands)
    status = COVERED if len(all_groups) == len(control.patterns) else PARTIAL
    why = "Tous les éléments attendus sont mentionnés." if status == COVERED else "Une partie seulement des éléments attendus est mentionnée."
    return Finding(control, status, best, why, "moyenne" if status == COVERED else "basse", True, cands)


JUDGE_SYSTEM = (
    "Tu es un architecte cybersécurité qui relit un dossier d'architecture. Tu juges UNIQUEMENT à partir du texte fourni. "
    "Si le texte ne permet pas de conclure, réponds 'unspecified'. N'invente rien. "
    'Réponds en JSON strict : {"status":"covered|partial|gap|unspecified","evidence":"citation EXACTE copiée du texte ou chaîne vide","rationale":"une phrase"}.'
    + UNTRUSTED_RULE
)


def judge_llm(control, arch, bm25, llm):
    cands = [arch.sentences[i] for i in bm25.top(control.query, 4)]
    if not cands:
        return Finding(control, UNSPEC, "", "Aucun passage du texte ne se rapporte à ce contrôle.", "moyenne", True, [])
    user = (f"Contrôle : {control.title}\nExigence : {control.requirement}\nRéférences : {', '.join(control.refs)}\n\n"
            "Passages du dossier (extraits les plus proches) :\n" + wrap_untrusted(cands))
    try:
        data = parse_json(llm.complete(JUDGE_SYSTEM, user))
        status = data.get("status", UNSPEC)
        if status not in LABEL:
            status = UNSPEC
        evidence, why = str(data.get("evidence", "")), str(data.get("rationale", ""))
    except Exception as e:  # réponse inutilisable : on ne devine pas
        return Finding(control, UNSPEC, "", f"Réponse du modèle inexploitable ({e}).", "basse", False, cands)
    verified = True
    if status in (COVERED, PARTIAL, GAP):
        # garde-fou anti-hallucination : la citation doit exister dans le dossier
        verified = bool(evidence) and _norm(evidence) in _norm(arch.text + " " + " ".join(arch.sentences))
        if not verified:
            why = "Citation non retrouvée dans le dossier : conclusion rétrogradée. " + why
            status, evidence = UNSPEC, ""
    return Finding(control, status, evidence, why, "moyenne" if verified else "basse", verified, cands)


# ---------------------------------------------------------------- challenger
CHALLENGE_SYSTEM = (
    "Tu es un architecte cybersécurité exigeant mais constructif. À partir d'un contrôle insuffisamment justifié, "
    "tu poses UNE question précise et proposes 2 alternatives argumentées avec leurs compromis. Tu ne décides pas. "
    'JSON strict : {"question":"...","alternatives":[{"option":"...","tradeoff":"..."}]}.' + UNTRUSTED_RULE
)


def challenge(finding, arch, llm=None):
    c = finding.control
    base = {"question": c.question, "alternatives": [{"option": o, "tradeoff": t} for o, t in c.alternatives], "source": "base de références"}
    if llm is None:
        return base
    user = (f"Contrôle : {c.title} ({', '.join(c.refs)})\nÉtat constaté : {LABEL[finding.status]}\nExtrait du dossier : {finding.evidence or '(rien)'}\n"
            f"Contexte :\n" + wrap_untrusted(arch.sentences[:25]))
    try:
        d = parse_json(llm.complete(CHALLENGE_SYSTEM, user))
        alts = [{"option": str(a.get("option", "")), "tradeoff": str(a.get("tradeoff", ""))} for a in d.get("alternatives", [])][:3]
        if d.get("question") and alts:
            return {"question": str(d["question"]), "alternatives": alts, "source": "LLM (à valider)"}
    except Exception:
        pass
    return base


# ---------------------------------------------------------------- vérificateur
def verify(findings, arch):
    """Agent Vérificateur (déterministe) : recoupe chaque verdict avec la base de règles et le texte.
    - la preuve citée doit exister dans le dossier ;
    - un « Couvert » doit montrer au moins un élément attendu dans sa preuve, sinon il est rétrogradé en « Partiel ».
    Retourne le nombre de verdicts corrigés."""
    corrected = 0
    haystack = _norm(arch.text + " " + " ".join(arch.sentences))
    for f in findings:
        if f.status in (UNSPEC,):
            continue
        if f.evidence and _norm(f.evidence) not in haystack:
            f.status, f.evidence, f.verified, f.confidence = UNSPEC, "", False, "basse"
            f.rationale = "Vérificateur : preuve introuvable dans le dossier. " + f.rationale
            corrected += 1
            continue
        if f.status == COVERED and f.evidence and not any(_rx(g).search(f.evidence) for g in f.control.patterns):
            f.status, f.confidence = PARTIAL, "basse"
            f.rationale = "Vérificateur : la preuve citée ne montre aucun élément attendu par le contrôle. " + f.rationale
            corrected += 1
    return corrected


# ---------------------------------------------------------------- orchestrateur
def review(text, llm=None, controls=None, embedder=None, audit=None):
    """Orchestrateur : Extractor -> Retrieval -> Judge -> Verifier -> Challenger. Chaque étape est tracée.
    Le dossier est traité comme non fiable : les tentatives d'injection sont signalées et neutralisées,
    et les données sensibles masquées avant tout envoi à un modèle."""
    audit = audit if audit is not None else AuditLog()
    trace = []

    def step(name, t0, **info):
        trace.append({"agent": name, "ms": round((time.perf_counter() - t0) * 1000, 1), **info})

    t0 = time.perf_counter()
    injections = scan_injection(text)
    llm_text, masked = (text, {})
    if llm is not None:
        llm_text, masked = redact(neutralise(text))
    arch = parse_architecture(llm_text)  # en mode LLM : version neutralisée et masquée
    controls = controls or load_controls()
    applicable = [c for c in controls if c.applies_to(text)]
    step("Extractor", t0, sentences=len(arch.sentences), flows=len(arch.flows), injections=len(injections), masked=sum(masked.values()))
    audit.record("review.start", mode="llm" if llm else "offline", model=getattr(llm, "model", None),
                 prompt_version=prompt_version(JUDGE_SYSTEM, CHALLENGE_SYSTEM) if llm else None,
                 input_sha256=__import__("hashlib").sha256(text.encode()).hexdigest(), injections=len(injections), masked=masked)

    t0 = time.perf_counter()
    bm25 = BM25(arch.sentences)
    retrieval = "BM25"
    if embedder is not None:
        from .embed import HybridRetriever
        from .llm import LLMError
        try:
            hybrid = HybridRetriever(arch.sentences, bm25, embedder)
            hybrid.prime([c.query for c in applicable])
            bm25, retrieval = hybrid, f"hybride BM25 + embeddings ({embedder.model})"
        except LLMError as e:
            retrieval = f"BM25 seul (embeddings indisponibles : {e})"
    step("Retrieval", t0, controls=len(applicable), method=retrieval)

    t0 = time.perf_counter()
    findings = [judge_llm(c, arch, bm25, llm) if llm else judge_offline(c, arch, bm25) for c in applicable]
    step("Judge", t0, verdicts=len(findings))

    t0 = time.perf_counter()
    corrected = verify(findings, arch)
    step("Verifier", t0, corrected=corrected)

    t0 = time.perf_counter()
    challenges = {f.control.id: challenge(f, arch, llm) for f in findings if f.status != COVERED}
    step("Challenger", t0, challenges=len(challenges))

    cnt = {k: sum(1 for f in findings if f.status == k) for k in LABEL}
    audit.record("review.end", verdicts=cnt, corrected_by_verifier=corrected)
    return {"arch": arch, "findings": findings, "challenges": challenges,
            "flows": flow_findings(arch.flows), "mode": "llm" if llm else "offline", "retrieval": retrieval,
            "skipped": [c.id for c in controls if not c.applies_to(text)],
            "security": {"injections": injections, "masked": masked}, "trace": trace, "audit": audit.entries}
