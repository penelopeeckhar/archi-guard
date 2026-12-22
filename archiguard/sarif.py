"""Export SARIF 2.1.0 : les points à traiter apparaissent dans l'onglet Sécurité de GitHub (Code Scanning)."""
import json

from .agents import COVERED, GAP, LABEL, PARTIAL, UNSPEC

LEVEL = {GAP: "error", PARTIAL: "warning", UNSPEC: "note"}
VERSION = "1.1.0"


def _line_of(evidence, source_text):
    if not evidence:
        return 1
    key = evidence.strip()[:60].lower()
    for n, line in enumerate(source_text.splitlines(), 1):
        if key and key in line.lower():
            return n
    return 1


def to_sarif(result, uri, source_text=""):
    findings = result["findings"]
    rules = [{"id": f.control.id, "name": f.control.title,
              "shortDescription": {"text": f.control.title},
              "fullDescription": {"text": f.control.requirement},
              "help": {"text": f.control.question},
              "properties": {"references": f.control.refs}} for f in findings]
    results = []
    for i, f in enumerate(findings):
        if f.status == COVERED:
            continue
        results.append({
            "ruleId": f.control.id, "ruleIndex": i, "level": LEVEL[f.status],
            "message": {"text": f"{LABEL[f.status]} : {f.control.title}. {f.rationale}".strip()},
            "locations": [{"physicalLocation": {"artifactLocation": {"uri": uri},
                                                "region": {"startLine": _line_of(f.evidence, source_text)}}}],
            "partialFingerprints": {"controlStatus": f"{f.control.id}:{f.status}"},
        })
    return {"$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0",
            "runs": [{"automationDetails": {"id": f"archi-guard/{uri}/"},
                      "tool": {"driver": {"name": "archi-guard", "version": VERSION,
                                           "informationUri": "https://github.com/penelopeeckhar/archi-guard", "rules": rules}},
                      "results": results}]}


def dumps(result, uri, source_text=""):
    return json.dumps(to_sarif(result, uri, source_text), ensure_ascii=False, indent=2)
