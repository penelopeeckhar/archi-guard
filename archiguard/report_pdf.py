"""Export PDF du rapport (nécessite reportlab : pip install reportlab)."""
import datetime
from xml.sax.saxutils import escape

from .agents import COVERED, GAP, LABEL, PARTIAL, RANK, UNSPEC

COLOR = {COVERED: "#1a7f37", PARTIAL: "#9a6700", GAP: "#cf222e", UNSPEC: "#6e7781"}
_MAP = {"→": "->", "≥": ">=", "≤": "<=", "’": "'", "…": "...", "§": "§"}


def _t(s):
    """Polices PDF standard = jeu WinAnsi : on remplace ce qui n'y est pas."""
    s = "".join(_MAP.get(ch, ch) for ch in (s or ""))
    return s.encode("cp1252", "replace").decode("cp1252")


def render_pdf(result, path, title="Revue d'architecture"):
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    except ImportError as e:
        raise RuntimeError("L'export PDF nécessite reportlab : pip install reportlab") from e

    ss = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9, leading=12)
    small = ParagraphStyle("s", parent=body, fontSize=7.5, leading=9.5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=17, textColor=colors.HexColor("#1F3864"))
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12, textColor=colors.HexColor("#1F3864"), spaceBefore=10)
    P = lambda txt, st=small: Paragraph(_t(escape(txt)), st)

    def tbl(rows, widths, head=True):
        t = Table(rows, colWidths=widths, repeatRows=1 if head else 0)
        st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d1d9")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
              ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
        if head:
            st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eaf0fa")))
        t.setStyle(TableStyle(st))
        return t

    f = result["findings"]
    n = len(f)
    cnt = {k: sum(1 for x in f if x.status == k) for k in LABEL}
    todo = sorted([x for x in f if x.status != COVERED], key=lambda x: (RANK[x.status], x.control.id))
    doc = SimpleDocTemplate(path, pagesize=landscape(A4), leftMargin=12 * mm, rightMargin=12 * mm,
                            topMargin=12 * mm, bottomMargin=12 * mm, title=_t(title))
    W = landscape(A4)[0] - 24 * mm
    out = [Paragraph(_t(escape(title)), h1),
           P(f"Généré le {datetime.date.today().isoformat()} - mode {result['mode']} - {n} contrôles applicables "
             f"({len(result['skipped'])} non applicables) - recherche : {result.get('retrieval', 'BM25')}", body),
           P("Ce rapport prépare la revue : il pose des questions et signale des points insuffisamment justifiés. "
             "Il ne remplace pas la décision de l'architecte.", body),
           Paragraph("1. Synthèse", h2),
           P(f"Couverture documentée : {cnt[COVERED]}/{n} ({round(100 * cnt[COVERED] / n) if n else 0} %) - "
             f"Partiel : {cnt[PARTIAL]} - Lacunes déclarées : {cnt[GAP]} - Non précisé : {cnt[UNSPEC]}. "
             "La couverture mesure ce qui est abordé dans le dossier, pas la qualité des choix.", body)]
    if todo:
        out.append(P("À traiter en priorité : " + " ; ".join(f"{x.control.id} {x.control.title}" for x in todo[:5]), body))

    if result["flows"]:
        out.append(Paragraph("2. Matrice de flux", h2))
        rows = [[P(h) for h in ("Flux", "Protocole", "Chiffré", "Authentifié", "Constat")]]
        for fl, name, notes in result["flows"]:
            rows.append([P(name), P(fl.protocol), P(fl.encrypted), P(fl.authenticated),
                         P("; ".join(f"{s} : {t}" for s, t in notes) or "RAS")])
        out.append(tbl(rows, [W * .27, W * .1, W * .08, W * .1, W * .45]))

    out.append(Paragraph("3. Matrice de conformité", h2))
    rows = [[P(h) for h in ("ID", "Contrôle", "Références", "État", "Preuve dans le dossier", "Confiance")]]
    for x in f:
        rows.append([P(x.control.id), P(x.control.title), P(", ".join(x.control.refs)),
                     Paragraph(f'<font color="{COLOR[x.status]}"><b>{LABEL[x.status]}</b></font>', small),
                     P(f"« {x.evidence} »" if x.evidence else "-"), P(x.confidence)])
    out.append(tbl(rows, [W * .06, W * .22, W * .2, W * .1, W * .34, W * .08]))

    out.append(Paragraph("4. Questions pour la revue et alternatives", h2))
    for x in todo:
        ch = result["challenges"][x.control.id]
        out.append(Paragraph(_t(f"<b>{escape(x.control.id)} - {escape(x.control.title)}</b> ({LABEL[x.status].lower()})"), body))
        out.append(P("Question : " + ch["question"], body))
        for a in ch["alternatives"]:
            out.append(P(f"- {a['option']} : {a['tradeoff']}", small))
        out.append(Spacer(1, 4))

    out.append(Paragraph("5. Décisions humaines", h2))
    rows = [[P(h) for h in ("Point", "Décision (retenue / écartée / risque accepté)", "Responsable", "Date", "Justification")]]
    rows += [[P(x.control.id), "", "", "", ""] for x in todo[:8]]
    out.append(tbl(rows, [W * .08, W * .3, W * .16, W * .1, W * .36]))
    doc.build(out)
    return path
