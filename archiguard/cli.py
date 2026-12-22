import argparse
import json
import sys
from pathlib import Path

from .agents import review
from .embed import EmbeddingClient
from .kb import load_controls
from .llm import ChatClient, LLMError
from .report import render


def main(argv=None):
    p = argparse.ArgumentParser(prog="archiguard", description="Challenger une architecture de cybersécurité.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("review", help="relire une description d'architecture (.md ou modèle C4 .dsl)")
    r.add_argument("file")
    r.add_argument("--mode", choices=["offline", "llm"], default="offline")
    r.add_argument("--out", help="fichier rapport .md (défaut : stdout)")
    r.add_argument("--json", help="export JSON des constats")
    r.add_argument("--pdf", help="export PDF du rapport (pip install reportlab)")
    r.add_argument("--html", help="export HTML autonome du rapport")
    r.add_argument("--sarif", help="export SARIF 2.1.0 (GitHub Code Scanning)")
    r.add_argument("--webhook", help="URL HTTPS notifiée avec un résumé signé (secret : ARCHIGUARD_WEBHOOK_SECRET)")
    r.add_argument("--audit", help="journal d'audit chaîné (JSONL)")
    r.add_argument("--fail-on-gap", action="store_true", help="code de sortie 1 s'il existe une lacune déclarée (pour la CI)")
    r.add_argument("--embeddings", action="store_true", help="recherche hybride BM25 + embeddings (ARCHIGUARD_EMBED_MODEL)")
    c = sub.add_parser("convert", help="convertir un modèle C4 (Structurizr DSL) en description Markdown")
    c.add_argument("file")
    c.add_argument("--out", help="fichier .md (défaut : stdout)")
    sub.add_parser("controls", help="lister la base de références")
    a = p.parse_args(argv)

    if a.cmd == "controls":
        for c in load_controls():
            print(f"{c.id}  {c.title}  [{', '.join(c.refs)}]")
        return 0

    text = Path(a.file).read_text(encoding="utf-8")
    if Path(a.file).suffix.lower() in (".dsl", ".c4"):
        from .c4 import dsl_to_markdown
        text = dsl_to_markdown(text)
        if a.cmd == "convert":
            if a.out:
                Path(a.out).write_text(text, encoding="utf-8")
                print(f"Markdown écrit : {a.out}")
            else:
                print(text)
            return 0
    elif a.cmd == "convert":
        print("Erreur : convert attend un fichier .dsl (Structurizr).", file=sys.stderr)
        return 2
    llm = None
    if a.mode == "llm":
        try:
            llm = ChatClient()
        except LLMError as e:
            print(f"Erreur : {e}", file=sys.stderr)
            return 2
    embedder = None
    if a.embeddings:
        try:
            embedder = EmbeddingClient()
        except LLMError as e:
            print(f"Erreur : {e}", file=sys.stderr)
            return 2
    from .security import AuditLog
    result = review(text, llm, embedder=embedder, audit=AuditLog(a.audit))
    md = render(result, title=f"Revue d'architecture — {Path(a.file).stem}")
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8")
        print(f"Rapport écrit : {a.out}")
    else:
        print(md)
    if a.html:
        from .report_html import render_html
        Path(a.html).write_text(render_html(result, title=f"Revue d'architecture — {Path(a.file).stem}"), encoding="utf-8")
        print(f"HTML écrit : {a.html}")
    if a.pdf:
        from .report_pdf import render_pdf
        try:
            render_pdf(result, a.pdf, title=f"Revue d'architecture - {Path(a.file).stem}")
            print(f"PDF écrit : {a.pdf}")
        except RuntimeError as e:
            print(f"Erreur : {e}", file=sys.stderr)
            return 2
    if a.sarif:
        from .sarif import dumps
        Path(a.sarif).write_text(dumps(result, Path(a.file).as_posix(), text), encoding="utf-8")
        print(f"SARIF écrit : {a.sarif}")
    if a.webhook:
        from .webhook import WebhookError, send, summary
        try:
            send(a.webhook, summary(result, Path(a.file).name))
            print("Webhook notifié")
        except (WebhookError, OSError) as e:
            print(f"Erreur webhook : {e}", file=sys.stderr)
            return 2
    if a.json:
        Path(a.json).write_text(json.dumps([
            {"id": f.control.id, "title": f.control.title, "status": f.status, "evidence": f.evidence,
             "rationale": f.rationale, "confidence": f.confidence} for f in result["findings"]],
            ensure_ascii=False, indent=2), encoding="utf-8")
    if a.fail_on_gap and any(f.status == "gap" for f in result["findings"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
