"""Rapport Markdown : synthèse, matrice de flux, matrice de conformité, questions, décisions humaines, limites."""
import datetime

from .agents import COVERED, GAP, LABEL, PARTIAL, RANK, UNSPEC

ICON = {COVERED: "✅", PARTIAL: "🟡", GAP: "🔴", UNSPEC: "⚪"}


def _cell(s):
    return (s or "—").replace("|", "\\|").replace("\n", " ")


def render(result, title="Revue d'architecture"):
    f = result["findings"]
    n = len(f)
    cnt = {k: sum(1 for x in f if x.status == k) for k in LABEL}
    score = round(100 * cnt[COVERED] / n) if n else 0
    out = [f"# {title}", "",
           f"*Généré le {datetime.date.today().isoformat()} — mode **{result['mode']}** — {n} contrôles applicables"
           f" ({len(result['skipped'])} non applicables) — recherche : {result.get('retrieval', 'BM25')}.*", "",
           "> Ce rapport prépare la revue : il pose des questions et signale des points insuffisamment justifiés. "
           "**Il ne remplace pas la décision de l'architecte.**", "",
           "## 1. Synthèse", "",
           f"- Couverture documentée (point abordé dans le dossier) : **{cnt[COVERED]}/{n} ({score} %)** — cela ne prouve ni la qualité ni la justification du choix",
           f"- Partiel : {cnt[PARTIAL]} — Lacunes déclarées : {cnt[GAP]} — Non précisé : {cnt[UNSPEC]}", ""]
    prio = sorted([x for x in f if x.status != COVERED], key=lambda x: (RANK[x.status], x.control.id))[:5]
    if prio:
        out += ["**À traiter en priorité :** " + " ; ".join(f"{x.control.id} {x.control.title} ({LABEL[x.status].lower()})" for x in prio), ""]

    sec = result.get("security", {})
    if sec.get("injections"):
        out += ["> ⚠️ **Tentative d'injection de prompt détectée dans le dossier** : " + " ; ".join(f"ligne {n} ({m})" for n, m, _ in sec["injections"][:5])
                + ". En mode llm ces lignes sont neutralisées avant l'envoi au modèle ; à faire examiner.", ""]
    if sec.get("masked"):
        out += ["*Données sensibles masquées avant envoi au modèle : " + ", ".join(f"{k} ×{v}" for k, v in sec["masked"].items()) + ".*", ""]

    if result["flows"]:
        out += ["## 2. Matrice de flux", "", "| Flux | Protocole | Chiffré | Authentifié | Constat |", "|---|---|---|---|---|"]
        for fl, name, notes in result["flows"]:
            sev = "; ".join(f"**{s}** : {t}" for s, t in notes) or "RAS"
            out.append(f"| {_cell(name)} | {_cell(fl.protocol)} | {_cell(fl.encrypted)} | {_cell(fl.authenticated)} | {sev} |")
        out.append("")

    out += ["## 3. Matrice de conformité", "", "| ID | Contrôle | Références | État | Preuve dans le dossier | Confiance |", "|---|---|---|---|---|---|"]
    for x in f:
        ev = f"« {x.evidence} »" if x.evidence else "—"
        out.append(f"| {x.control.id} | {_cell(x.control.title)} | {_cell(', '.join(x.control.refs))} | {ICON[x.status]} {LABEL[x.status]} | {_cell(ev)} | {x.confidence} |")
    out.append("")

    out += ["## 4. Questions pour la revue et alternatives", ""]
    todo = [x for x in f if x.status != COVERED]
    if not todo:
        out += ["Aucun point à challenger selon la base de références.", ""]
    for x in sorted(todo, key=lambda x: (RANK[x.status], x.control.id)):
        ch = result["challenges"][x.control.id]
        out += [f"### {x.control.id} — {x.control.title} ({LABEL[x.status].lower()})", "",
                f"**Question :** {ch['question']}", ""]
        if x.rationale:
            out += [f"*Constat :* {x.rationale}", ""]
        for a in ch["alternatives"]:
            out.append(f"- **{a['option']}** — {a['tradeoff']}")
        out += ["", f"*Origine : {ch['source']}.*", ""]

    out += ["## 5. Décisions humaines", "",
            "| Point | Décision (retenue / écartée / risque accepté) | Responsable | Date | Justification |", "|---|---|---|---|---|"]
    for x in sorted(todo, key=lambda x: (RANK[x.status], x.control.id))[:8]:
        out.append(f"| {x.control.id} | | | | |")
    out += ["", "## 6. Limites de confiance", "",
            "- **Le rapport ne juge que le texte fourni** : un contrôle « Non précisé » n'est pas forcément absent, il n'est pas documenté.",
            "- Mode **offline** : détection par motifs et mots-clés, sensible à la formulation (faux négatifs possibles, négations simples seulement).",
            "- Mode **llm** : chaque citation est vérifiée dans le dossier ; une citation introuvable rétrograde la conclusion en « Non précisé ».",
            "- La base de références (OWASP Top 10 2021, OWASP LLM, CIS Controls v8, ISO/IEC 27001:2022 Annexe A, RGPD, MITRE ATLAS, EU AI Act, NIST AI RMF, ISO/IEC 42001) est un échantillon ciblé, pas un référentiel exhaustif.",
            "- Les alternatives proposées sont des pistes argumentées à discuter, pas des recommandations."]
    if result.get("trace"):
        out += ["", "## 7. Trace d'exécution des agents", "", "| Agent | Durée (ms) | Détail |", "|---|---|---|"]
        for t in result["trace"]:
            d = ", ".join(f"{k} = {v}" for k, v in t.items() if k not in ("agent", "ms"))
            out.append(f"| {t['agent']} | {t['ms']} | {_cell(d)} |")
    return "\n".join(out) + "\n"
