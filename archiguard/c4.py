"""Lecture d'un modèle C4 écrit en Structurizr DSL (sous-ensemble) et conversion vers la description Markdown de archi-guard.

Éléments reconnus : person, softwareSystem, container, component, deploymentNode, infrastructureNode.
Relations : `a -> b "description" "technologie"`.
Propriétés de sécurité (facultatives) : sur un élément `properties { "mfa" "TOTP obligatoire" }` -> phrase de prose ;
sur une relation `properties { "encrypted" "true" "authenticated" "true" "data" "comptes" }` -> colonnes de la matrice de flux.
Sans propriété, le chiffrement est déduit de la technologie (HTTPS, TLS, SSH -> oui ; HTTP, FTP, Telnet -> non), sinon laissé « non précisé »."""
import re

KINDS = ("person", "softwaresystem", "container", "component", "deploymentnode", "infrastructurenode")
KIND_FR = {"person": "personne", "softwaresystem": "système", "container": "conteneur", "component": "composant",
           "deploymentnode": "nœud de déploiement", "infrastructurenode": "nœud d'infrastructure"}
SKIP_BLOCKS = ("views", "styles", "configuration", "theme", "branding", "terminology", "animation", "autolayout")
_TOK = re.compile(r'"((?:[^"\\]|\\.)*)"|(\S+)')
_ELEM = re.compile(r'^(?:([\w.-]+)\s*=\s*)?(person|softwareSystem|container|component|deploymentNode|infrastructureNode)\b\s*(.*)$', re.I)
_REL = re.compile(r'^([\w.-]+)\s*->\s*([\w.-]+)\s*(.*)$')
_ENC_YES = re.compile(r"\b(https|tls|mtls|ssl|ssh|sftp|wss|amqps|grpcs|ldaps)\b|tls", re.I)
_ENC_NO = re.compile(r"\b(http|ftp|telnet|ws|ldap|amqp)\b(?!s)", re.I)
_AUTH_YES = re.compile(r"jwt|oauth|oidc|mtls|clé d'api|api key|cl[ée] api|session|jeton|token|certificat|mfa|kerberos|saml", re.I)


def _strip(line):
    out, q = [], False
    for i, ch in enumerate(line):
        if ch == '"':
            q = not q
        if not q and (line.startswith("//", i) or ch == "#"):
            break
        out.append(ch)
    return "".join(out).strip()


def _args(s):
    return [(m.group(1) if m.group(1) is not None else m.group(2)).replace('\\"', '"') for m in _TOK.finditer(s)]


def _bool(v):
    v = v.strip().lower()
    return "oui" if v in {"true", "yes", "oui", "1"} else ("non" if v in {"false", "no", "non", "0"} else "")


def parse_dsl(text):
    elems, rels, order = {}, [], []
    ws_name = ws_desc = ""
    stack = []            # (kind, objet)
    path = []             # identifiants parents pour les références hiérarchiques
    for raw in text.splitlines():
        line = _strip(raw)
        if not line:
            continue
        opens, closes = line.endswith("{"), line.startswith("}")
        body = line.rstrip("{").strip() if opens else line
        if closes:
            if stack:
                kind, obj = stack.pop()
                if kind == "element" and path:
                    path.pop()
            line = line.lstrip("}").strip()
            if not line:
                continue
            body, opens = line.rstrip("{").strip(), line.endswith("{")
        in_skip = any(k == "skip" for k, _ in stack)
        top = stack[-1] if stack else (None, None)
        if in_skip:
            if opens:
                stack.append(("skip", None))
            continue
        low = body.split(None, 1)[0].lower() if body else ""
        if top[0] == "props":
            a = _args(body)
            if len(a) >= 2:
                tgt = top[1]
                for i in range(0, len(a) - 1, 2):
                    tgt["props"][a[i].lower()] = a[i + 1]
            if opens:
                stack.append(("skip", None))
            continue
        m = _ELEM.match(body)
        r = _REL.match(body)
        if m and not r:
            ident, kind, rest = m.group(1), m.group(2).lower(), m.group(3).rstrip("{").strip()
            a = _args(rest)
            e = {"id": ident or f"_e{len(order)}", "kind": kind, "name": a[0] if a else (ident or "?"),
                 "desc": a[1] if len(a) > 1 else "", "tech": a[2] if len(a) > 2 and kind in ("container", "component", "deploymentnode", "infrastructurenode") else "",
                 "props": {}, "parent": path[-1] if path else None}
            elems[e["id"]] = e
            if path:
                elems[".".join(path + [e["id"]])] = e
            order.append(e)
            if opens:
                stack.append(("element", e)); path.append(e["id"])
            continue
        if r:
            a = _args(r.group(3).rstrip("{").strip())
            rel = {"src": r.group(1), "dst": r.group(2), "desc": a[0] if a else "", "tech": a[1] if len(a) > 1 else "", "props": {}}
            rels.append(rel)
            if opens:
                stack.append(("rel", rel))
            continue
        if low == "workspace":
            a = _args(body[len("workspace"):].rstrip("{"))
            ws_name, ws_desc = (a[0] if a else ""), (a[1] if len(a) > 1 else "")
            if opens:
                stack.append(("block", None))
            continue
        if low in SKIP_BLOCKS:
            if opens:
                stack.append(("skip", None))
            continue
        if low == "properties" and top[0] in ("element", "rel"):
            if opens:
                stack.append(("props", top[1]))
            continue
        if top[0] in ("element", "rel") and low in ("description", "technology"):
            a = _args(body.split(None, 1)[1] if " " in body else "")
            if a:
                top[1]["desc" if low == "description" else "tech"] = a[0]
            continue
        if opens:                       # model, group, enterprise, deploymentEnvironment, ...
            stack.append(("block", None))
    return {"name": ws_name, "desc": ws_desc, "elements": order, "by_id": elems, "relations": rels}


def _protocol_flags(rel):
    tech, props = rel["tech"], rel["props"]
    probe = f"{tech} {rel['desc']}"
    enc = _bool(props.get("encrypted", "")) or ("oui" if _ENC_YES.search(tech) else ("non" if _ENC_NO.search(tech) else ""))
    auth = _bool(props.get("authenticated", "")) or ("oui" if _AUTH_YES.search(probe) else "")
    return enc, auth


def dsl_to_markdown(text):
    m = parse_dsl(text)
    title = m["name"] or "modèle C4"
    out = [f"# Architecture — {title}", ""]
    if m["desc"]:
        out += [m["desc"].rstrip(".") + ".", ""]
    out.append("## Éléments")
    for e in m["elements"]:
        tech = f", {e['tech']}" if e["tech"] else ""
        d = f" : {e['desc'].rstrip('.')}." if e["desc"] else "."
        out.append(f"- {e['name']} ({KIND_FR[e['kind']]}{tech}){d}")
        for k, v in e["props"].items():
            out.append(f"- {e['name']} — {k} : {v.rstrip('.')}.")
    out += ["", "## Flux", "", "| Source | Destination | Protocole | Chiffré | Authentifié | Données |", "|---|---|---|---|---|---|"]
    for r in m["relations"]:
        src = m["by_id"].get(r["src"], {}).get("name", r["src"])
        dst = m["by_id"].get(r["dst"], {}).get("name", r["dst"])
        enc, auth = _protocol_flags(r)
        data = r["props"].get("data", r["desc"])
        out.append(f"| {src} | {dst} | {r['tech'] or ''} | {enc} | {auth} | {data} |")
    return "\n".join(out) + "\n"
