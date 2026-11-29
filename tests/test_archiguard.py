import contextlib
import io
import json
import os
import unittest
from pathlib import Path

from archiguard.agents import COVERED, GAP, UNSPEC, flow_findings, judge_llm, parse_architecture, review
from archiguard.cli import main
from archiguard.kb import BM25, load_controls
from archiguard.report import render

EX = Path(__file__).resolve().parent.parent / "examples"


def quiet_main(argv):
    """Appelle la CLI sans polluer la sortie des tests."""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return main(argv)


def status(result, cid):
    return next(f for f in result["findings"] if f.control.id == cid)


class FakeLLM:
    def __init__(self, reply):
        self.reply, self.calls = reply, []

    def complete(self, system, user):
        self.calls.append(user)
        return self.reply(user) if callable(self.reply) else self.reply


class Parsing(unittest.TestCase):
    def test_flow_table_is_parsed(self):
        a = parse_architecture((EX / "boutique-faible.md").read_text(encoding="utf-8"))
        self.assertEqual(len(a.flows), 3)
        self.assertEqual(a.flows[0].protocol, "HTTP")
        self.assertTrue(any(s.startswith("Flux Navigateur") for s in a.sentences))

    def test_unencrypted_flow_is_high(self):
        a = parse_architecture((EX / "boutique-faible.md").read_text(encoding="utf-8"))
        notes = {name: n for _, name, n in flow_findings(a.flows)}
        self.assertIn(("Élevé", "flux non chiffré"), notes["Navigateur → Serveur web"])
        self.assertEqual(notes["Serveur web → Passerelle de paiement"], [])


class Retrieval(unittest.TestCase):
    def test_bm25_finds_the_relevant_sentence(self):
        docs = ["Le serveur est en Node.js.", "Les mots de passe sont hachés avec scrypt.", "Le front est statique."]
        self.assertEqual(BM25(docs).top("hachage des mots de passe scrypt", 1), [1])

    def test_kb_loads_with_references(self):
        cs = load_controls()
        self.assertGreaterEqual(len(cs), 51)
        self.assertTrue(all(c.refs and c.question for c in cs))


class OfflineJudge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.weak = review((EX / "boutique-faible.md").read_text(encoding="utf-8"))
        cls.good = review((EX / "vadtd.md").read_text(encoding="utf-8"))

    def test_antipatterns_are_gaps(self):
        for cid in ("AG-02", "AG-04", "AG-06", "AG-09", "AG-11", "AG-24"):
            self.assertEqual(status(self.weak, cid).status, GAP, cid)

    def test_declared_absence_is_gap(self):
        self.assertEqual(status(self.weak, "AG-01").status, GAP)
        self.assertEqual(status(self.weak, "AG-12").status, GAP)  # « sans conservation définie »

    def test_documented_controls_are_covered(self):
        for cid in ("AG-01", "AG-02", "AG-09", "AG-12", "AG-18", "AG-26"):
            self.assertEqual(status(self.good, cid).status, COVERED, cid)

    def test_enforcement_phrase_is_not_a_gap(self):
        # « refuse les outils admin sans MFA » est une exigence appliquée, pas une absence
        self.assertEqual(status(self.good, "AG-05").status, COVERED)

    def test_no_word_inside_word_match(self):
        # « cascade » ne doit pas faire croire à une analyse SCA ; « verrouillé » n'est pas un lockfile
        f = status(self.good, "AG-17")
        self.assertIn("package-lock", f.evidence)

    def test_missing_topic_is_unspecified_not_absent(self):
        self.assertEqual(status(self.good, "AG-20").status, UNSPEC)

    def test_llm_controls_only_when_llm_is_mentioned(self):
        self.assertIn("AG-25", self.weak["skipped"])
        self.assertNotIn("AG-25", self.good["skipped"])


class LLMJudge(unittest.TestCase):
    TEXT = "Les mots de passe sont hachés avec scrypt et un sel. Le site est en HTTPS."

    def run_judge(self, reply, cid="AG-02"):
        arch = parse_architecture(self.TEXT)
        c = next(c for c in load_controls() if c.id == cid)
        return judge_llm(c, arch, BM25(arch.sentences), FakeLLM(reply))

    def test_verified_quote_is_kept(self):
        r = self.run_judge('```json\n{"status":"covered","evidence":"Les mots de passe sont hachés avec scrypt et un sel.","rationale":"ok"}\n```')
        self.assertEqual((r.status, r.verified), (COVERED, True))

    def test_invented_quote_is_downgraded(self):
        r = self.run_judge('{"status":"covered","evidence":"Argon2id avec poivre HSM","rationale":"ok"}')
        self.assertEqual((r.status, r.verified), (UNSPEC, False))
        self.assertEqual(r.evidence, "")

    def test_garbage_answer_is_not_guessed(self):
        r = self.run_judge("Je ne sais pas.")
        self.assertEqual(r.status, UNSPEC)

    def test_review_with_llm_uses_it_and_challenges(self):
        def reply(user):
            if "Contrôle :" in user and "Passages du dossier" in user:
                return '{"status":"unspecified","evidence":"","rationale":"rien"}'
            return '{"question":"Et la rotation ?","alternatives":[{"option":"A","tradeoff":"x"},{"option":"B","tradeoff":"y"}]}'
        res = review(self.TEXT, FakeLLM(reply))
        self.assertEqual(res["mode"], "llm")
        ch = next(iter(res["challenges"].values()))
        self.assertEqual(ch["source"], "LLM (à valider)")


class Report(unittest.TestCase):
    def test_sections_and_human_decision_table(self):
        md = render(review((EX / "boutique-faible.md").read_text(encoding="utf-8")))
        for h in ("## 1. Synthèse", "## 2. Matrice de flux", "## 3. Matrice de conformité", "## 4. Questions", "## 5. Décisions humaines", "## 6. Limites de confiance"):
            self.assertIn(h, md)
        self.assertIn("Il ne remplace pas la décision de l'architecte", md)

    def test_cli_llm_mode_needs_a_model(self):
        for k in ("ARCHIGUARD_MODEL", "ARCHIGUARD_API_KEY", "OPENROUTER_API_KEY"):
            os.environ.pop(k, None)
        self.assertEqual(quiet_main(["review", str(EX / "vadtd.md"), "--mode", "llm"]), 2)


class Extensions(unittest.TestCase):
    def test_new_framework_refs_present(self):
        refs = " ".join(r for c in load_controls() for r in c.refs)
        for k in ("ISO 27001 A.8.24", "MITRE ATLAS AML.T0051", "RGPD art. 33"):
            self.assertIn(k, refs)

    def test_retention_gap_and_md5_flagged_on_weak_shop(self):
        r = review((EX / "boutique-faible.md").read_text(encoding="utf-8"))
        self.assertEqual(status(r, "AG-29").status, GAP)
        self.assertEqual(status(r, "AG-35").status, GAP)

    def test_cndp_declaration_is_not_a_breach_procedure(self):
        r = review((EX / "vadtd.md").read_text(encoding="utf-8"))
        self.assertEqual(status(r, "AG-31").status, UNSPEC)

    def test_hybrid_retriever_fuses_and_falls_back(self):
        from archiguard.embed import HybridRetriever
        from archiguard.llm import LLMError

        class Fake:
            model = "fake"
            def embed(self, texts):  # « secret » et « coffre » = même concept (synonymes)
                return [[1.0 if ("secret" in t.lower() or "coffre" in t.lower()) else 0.0, 1.0 if "logo" in t.lower() else 0.0] for t in texts]

        docs = ["Le coffre protège les clés.", "Le logo est bleu.", "Un secret est stocké."]
        h = HybridRetriever(docs, BM25(docs), Fake())
        self.assertIn(0, h.top("secret", 2))          # trouvé par similarité vectorielle, sans mot commun
        class Broken(Fake):
            calls = 0
            def embed(self, texts):
                Broken.calls += 1
                if Broken.calls > 1:
                    raise LLMError("hors ligne")
                return super().embed(texts)
        h2 = HybridRetriever(docs, BM25(docs), Broken())
        self.assertEqual(h2.top("logo bleu", 1), [1])  # repli BM25
        self.assertFalse(h2.dense_ok)

    def test_review_reports_retrieval_mode(self):
        class Fake:
            model = "fake"
            def embed(self, texts):
                return [[float(len(t) % 3), 1.0] for t in texts]
        r = review((EX / "boutique-faible.md").read_text(encoding="utf-8"), embedder=Fake())
        self.assertIn("hybride", r["retrieval"])
        self.assertEqual(review("Un site.")["retrieval"], "BM25")

    def test_pdf_export_and_cli(self):
        import tempfile
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("reportlab absent")
        with tempfile.TemporaryDirectory() as d:
            pdf = Path(d) / "r.pdf"
            self.assertEqual(quiet_main(["review", str(EX / "boutique-faible.md"), "--out", str(Path(d) / "r.md"), "--pdf", str(pdf)]), 0)
            self.assertTrue(pdf.read_bytes().startswith(b"%PDF"))

    def test_embeddings_flag_requires_model(self):
        old = os.environ.pop("ARCHIGUARD_EMBED_MODEL", None)
        try:
            self.assertEqual(quiet_main(["review", str(EX / "vadtd.md"), "--embeddings"]), 2)
        finally:
            if old:
                os.environ["ARCHIGUARD_EMBED_MODEL"] = old


DSL = """
workspace "Demo" "Une demo." {
    !identifiers hierarchical
    model {
        u = person "Client"
        s = softwareSystem "Shop" "Boutique." {
            web = container "Web" "Front." "Node.js" {
                properties {
                    "mfa" "TOTP obligatoire"
                }
            }
            db = container "Base" "Données." "PostgreSQL"
        }
        pay = softwareSystem "Paiement"
        u -> s.web "Achète" "HTTP"
        s.web -> s.db "Lit" "TCP" {
            properties {
                "encrypted" "false"
                "data" "commandes"
            }
        }
        s.web -> pay "Paye" "HTTPS, clé d'API"   // commentaire
    }
    views {
        systemContext s { include * }
    }
}
"""


class C4Tests(unittest.TestCase):
    def test_parse_elements_relations_and_skip_views(self):
        from archiguard.c4 import parse_dsl
        m = parse_dsl(DSL)
        self.assertEqual([e["name"] for e in m["elements"]], ["Client", "Shop", "Web", "Base", "Paiement"])
        self.assertEqual(len(m["relations"]), 3)
        self.assertEqual(m["by_id"]["s.web"]["props"]["mfa"], "TOTP obligatoire")

    def test_markdown_flows_infer_encryption_and_use_properties(self):
        from archiguard.c4 import dsl_to_markdown
        from archiguard.agents import parse_architecture, flow_findings
        md = dsl_to_markdown(DSL)
        self.assertIn("| Client | Web | HTTP | non |", md)          # HTTP -> non chiffré
        self.assertIn("| Web | Base | TCP | non |", md)             # propriété explicite
        self.assertIn("| Web | Paiement | HTTPS, clé d'API | oui | oui |", md)
        arch = parse_architecture(md)
        self.assertEqual(len(arch.flows), 3)
        notes = {name: n for _f, name, n in flow_findings(arch.flows)}
        self.assertTrue(any("non chiffré" in t for _s, t in notes["Client → Web"]))

    def test_review_dsl_matches_markdown_example(self):
        from archiguard.c4 import dsl_to_markdown
        a = review(dsl_to_markdown((EX / "vadtd.dsl").read_text(encoding="utf-8")))
        b = review((EX / "vadtd.md").read_text(encoding="utf-8"))
        sa = {x.control.id: x.status for x in a["findings"]}
        sb = {x.control.id: x.status for x in b["findings"]}
        diff = [k for k in sb if sa.get(k) != sb[k]]
        self.assertLessEqual(len(diff), 2, diff)

    def test_cli_convert_and_review_dsl(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "m.md"
            self.assertEqual(quiet_main(["convert", str(EX / "vadtd.dsl"), "--out", str(out)]), 0)
            self.assertIn("## Flux", out.read_text(encoding="utf-8"))
            self.assertEqual(quiet_main(["review", str(EX / "vadtd.dsl"), "--out", str(Path(d) / "r.md")]), 0)
            self.assertEqual(quiet_main(["convert", str(EX / "vadtd.md")]), 2)


class HtmlAndFrameworks(unittest.TestCase):
    def test_html_report_is_self_contained_and_escaped(self):
        from archiguard.report_html import render_html
        r = review("Un site <script>alert(1)</script> en HTTP.\n\n| Source | Destination | Protocole | Chiffré | Authentifié | Données |\n|---|---|---|---|---|---|\n| A | B | HTTP | non | non | x |")
        h = render_html(r, "T <b>")
        self.assertTrue(h.startswith("<!doctype html>"))
        self.assertNotIn("<script>alert(1)</script>", h)
        self.assertIn("T &lt;b&gt;", h)
        self.assertNotIn("<script", h)
        self.assertIn("flux non chiffré", h)

    def test_cli_html_export(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            html = Path(d) / "r.html"
            self.assertEqual(quiet_main(["review", str(EX / "boutique-faible.md"), "--html", str(html)]), 0)
            self.assertIn("Matrice de conformité", html.read_text(encoding="utf-8"))

    def test_nis2_iso27002_asvs_references_present(self):
        refs = " ".join(r for c in load_controls() for r in c.refs)
        for k in ("NIS2 art. 21(2)(f)", "NIS2 art. 23", "ISO 27002 §8.5", "ISO 27002 §6.3", "OWASP ASVS (authentification)"):
            self.assertIn(k, refs)

    def test_weak_shop_upload_and_nis2_not_applicable(self):
        r = review((EX / "boutique-faible.md").read_text(encoding="utf-8"))
        ids = {x.control.id for x in r["findings"]}
        self.assertNotIn("AG-42", ids)               # NIS2 : seulement si le contexte l'évoque
        self.assertEqual(status(r, "AG-24").status, GAP)


if __name__ == "__main__":
    unittest.main()
