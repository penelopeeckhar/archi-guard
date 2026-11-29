"""Export HTML du rapport : une seule page autonome (CSS intégré, sans script), imprimable en PDF depuis le navigateur."""
import datetime
from html import escape

from .agents import COVERED, GAP, LABEL, PARTIAL, RANK, UNSPEC

CSS = """
:root{--ink:#1f2933;--blue:#1F3864;--line:#d0d7de;--ok:#1a7f37;--part:#9a6700;--gap:#cf222e;--unk:#6e7781}
*{box-sizing:border-box}body{font:15px/1.5 system-ui,Segoe UI,Calibri,sans-serif;color:var(--ink);max-width:1100px;margin:2rem auto;padding:0 1rem}
h1{color:var(--blue);margin-bottom:.2rem}h2{color:var(--blue);border-bottom:2px solid var(--blue);padding-bottom:.2rem;margin-top:2rem}
.meta{color:#57606a}.note{background:#eef4ff;border-left:4px solid var(--blue);padding:.6rem .9rem;margin:1rem 0}
table{border-collapse:collapse;width:100%;margin:.6rem 0;font-size:14px}th,td{border:1px solid var(--line);padding:.4rem .5rem;vertical-align:top;text-align:left}
th{background:#eaf0fa}td:first-child{white-space:nowrap}.b{display:inline-block;padding:.05rem .5rem;border-radius:1rem;color:#fff;font-weight:600;font-size:12.5px;white-space:nowrap}
.covered{background:var(--ok)}.partial{background:var(--part)}.gap{background:var(--gap)}.unspecified{background:var(--unk)}
.cards{display:flex;gap:.8rem;flex-wrap:wrap}.card{flex:1;min-width:150px;border:1px solid var(--line);border-radius:8px;padding:.6rem .9rem}
.card b{font-size:26px;display:block}.bar{display:flex;height:14px;border-radius:7px;overflow:hidden;margin:.8rem 0}
details{border:1px solid var(--line);border-radius:6px;padding:.5rem .8rem;margin:.5rem 0}summary{cursor:pointer;font-weight:600}
.ev{color:#57606a;font-style:italic}.hi{color:var(--gap);font-weight:600}@media print{details{break-inside:avoid}body{margin:0}}
"""


def render_html(result, title="Revue d'architecture"):
    e = escape
    f = result["findings"]
    n = len(f)
    cnt = {k: sum(1 for x in f if x.status == k) for k in LABEL}
    todo = sorted([x for x in f if x.status != COVERED], key=lambda x: (RANK[x.status], x.control.id))
    badge = lambda s: f'<span class="b {s}">{e(LABEL[s])}</span>'
    o = [f"<!doctype html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
         f"<title>{e(title)}</title><style>{CSS}</style></head><body>",
         f"<h1>{e(title)}</h1>",
         f"<p class='meta'>Généré le {datetime.date.today().isoformat()} — mode <b>{e(result['mode'])}</b> — {n} contrôles applicables "
         f"({len(result['skipped'])} non applicables) — recherche : {e(result.get('retrieval', 'BM25'))}</p>",
         "<div class='note'>Ce rapport prépare la revue : il pose des questions et signale des points insuffisamment justifiés. "
         "<b>Il ne remplace pas la décision de l'architecte.</b></div>",
         "<h2>1. Synthèse</h2>", "<div class='cards'>"]
    pct = round(100 * cnt[COVERED] / n) if n else 0
    o.append(f"<div class='card'>Couverture documentée<b>{cnt[COVERED]}/{n} ({pct} %)</b></div>")
    for s in (PARTIAL, GAP, UNSPEC):
        o.append(f"<div class='card'>{e(LABEL[s])}<b>{cnt[s]}</b></div>")
    o.append("</div><div class='bar'>" + "".join(
        f"<div class='{s}' style='width:{100 * cnt[s] / n if n else 0:.1f}%' title='{e(LABEL[s])} : {cnt[s]}'></div>"
        for s in (COVERED, PARTIAL, UNSPEC, GAP)) + "</div>")
    o.append("<p class='meta'>La couverture mesure ce qui est abordé dans le dossier, pas la qualité des choix.</p>")
    if todo:
        o.append("<p><b>À traiter en priorité :</b></p><ul>" + "".join(
            f"<li>{e(x.control.id)} {e(x.control.title)} — {badge(x.status)}</li>" for x in todo[:5]) + "</ul>")

    if result["flows"]:
        o.append("<h2>2. Matrice de flux</h2><table><tr><th>Flux</th><th>Protocole</th><th>Chiffré</th><th>Authentifié</th><th>Constat</th></tr>")
        for fl, name, notes in result["flows"]:
            cons = "; ".join(f"{s} : {t}" for s, t in notes)
            o.append(f"<tr><td>{e(name)}</td><td>{e(fl.protocol)}</td><td>{e(fl.encrypted)}</td><td>{e(fl.authenticated)}</td>"
                     f"<td>{'<span class=hi>' + e(cons) + '</span>' if notes else 'RAS'}</td></tr>")
        o.append("</table>")

    o.append("<h2>3. Matrice de conformité</h2><table><tr><th>ID</th><th>Contrôle</th><th>Références</th><th>État</th><th>Preuve dans le dossier</th><th>Confiance</th></tr>")
    for x in f:
        ev = f"<span class='ev'>« {e(x.evidence)} »</span>" if x.evidence else "—"
        o.append(f"<tr><td>{e(x.control.id)}</td><td>{e(x.control.title)}</td><td>{e(', '.join(x.control.refs))}</td>"
                 f"<td>{badge(x.status)}</td><td>{ev}</td><td>{e(x.confidence)}</td></tr>")
    o.append("</table><h2>4. Questions pour la revue et alternatives</h2>")
    for x in todo:
        ch = result["challenges"][x.control.id]
        o.append(f"<details><summary>{e(x.control.id)} — {e(x.control.title)} {badge(x.status)}</summary><p><b>Question :</b> {e(ch['question'])}</p><ul>"
                 + "".join(f"<li><b>{e(a['option'])}</b> — {e(a['tradeoff'])}</li>" for a in ch["alternatives"]) + "</ul></details>")
    o.append("<h2>5. Décisions humaines</h2><table><tr><th>Point</th><th>Décision (retenue / écartée / risque accepté)</th><th>Responsable</th><th>Date</th><th>Justification</th></tr>")
    o += [f"<tr><td>{e(x.control.id)}</td><td></td><td></td><td></td><td></td></tr>" for x in todo[:8]]
    o.append("</table></body></html>")
    return "\n".join(o)
