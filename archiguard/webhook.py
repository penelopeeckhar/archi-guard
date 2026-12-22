"""Notification sortante (Slack, Jira Automation, outil interne) : résumé JSON signé HMAC-SHA256.
Protections : HTTPS obligatoire (sauf localhost en test), refus des adresses privées (SSRF), délai maximal."""
import hashlib
import hmac
import ipaddress
import json
import os
import socket
import urllib.parse
import urllib.request


class WebhookError(ValueError):
    pass


def check_url(url, allow_local=False):
    u = urllib.parse.urlparse(url)
    if u.scheme not in ("https", "http") or not u.hostname:
        raise WebhookError("URL de webhook invalide")
    if u.scheme == "http" and not (allow_local and u.hostname in ("localhost", "127.0.0.1")):
        raise WebhookError("HTTPS obligatoire")
    if allow_local and u.hostname in ("localhost", "127.0.0.1"):
        return url
    try:
        addrs = {ipaddress.ip_address(a[4][0]) for a in socket.getaddrinfo(u.hostname, u.port or 443)}
    except (socket.gaierror, ValueError) as e:
        raise WebhookError(f"hôte introuvable : {e}")
    if any(a.is_private or a.is_loopback or a.is_link_local or a.is_reserved for a in addrs):
        raise WebhookError("adresse privée refusée (protection SSRF)")
    return url


def summary(result, name):
    f = result["findings"]
    cnt = {k: sum(1 for x in f if x.status == k) for k in ("covered", "partial", "gap", "unspecified")}
    top = [f"{x.control.id} {x.control.title}" for x in f if x.status == "gap"][:5]
    return {"tool": "archi-guard", "document": name, "mode": result["mode"], "counts": cnt, "top_gaps": top,
            "injections_detected": len(result.get("security", {}).get("injections", []))}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Une redirection pourrait mener vers une adresse interne après la vérification : on la refuse."""

    def redirect_request(self, *args, **kwargs):
        return None


def sign(body, secret):
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def send(url, payload, secret=None, allow_local=False, timeout=10):
    check_url(url, allow_local)
    secret = secret or os.environ.get("ARCHIGUARD_WEBHOOK_SECRET", "")
    body = json.dumps(payload, ensure_ascii=False).encode()
    headers = {"Content-Type": "application/json"}
    if secret:
        headers["X-ArchiGuard-Signature"] = sign(body, secret)
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout) as r:
        return r.status
