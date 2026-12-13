"""Transactional email (Emergent managed Resend): newsletter welcome + contact auto-reply/notification."""
import os
import re
import ipaddress
import logging
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlparse

import httpx

logger = logging.getLogger("zidsys.email")

EMAIL_BASE_URL = "https://integrations.emergentagent.com"

_SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "goo.gl", "rebrand.ly")
_CRED_ASK = ("reply with your password", "reply with the code", "send your password", "cvv",
             "send us your password", "enter your password below", "confirm your card number",
             "your full card number", "seed phrase", "recovery phrase", "verify your card",
             "social security number", "confirm your bank details")
_HOSTISH = re.compile(r"\b(?:https?://)?((?:[a-z0-9-]+\.)+[a-z]{2,})", re.I)


def _host_ok(host: str) -> bool:
    if not host or "xn--" in host:
        return False
    try:
        ipaddress.ip_address(host)
        return False
    except ValueError:
        pass
    return not any(host == s or host.endswith("." + s) for s in _SHORTENERS)


def _same_site(shown: str, real: str) -> bool:
    return shown == real or real.endswith("." + shown) or shown.endswith("." + real)


class _EmailScan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags, self.urls, self.anchors = set(), [], []
        self._href, self._text = None, []

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag.lower())
        self.urls += [v for k, v in attrs if k.lower() in ("href", "src") and v]
        if tag.lower() == "a":
            self._href = dict((k.lower(), v) for k, v in attrs).get("href")
            self._text = []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "a" and self._href is not None:
            self.anchors.append((self._href, "".join(self._text)))
            self._href, self._text = None, []


def _assert_safe_email(subject: str, html: str) -> None:
    scan = _EmailScan()
    scan.feed(html)
    if scan.tags & {"form", "input", "textarea", "select"}:
        raise ValueError("No forms or input fields in email (G2)")
    body = f"{subject}\n{html}".lower()
    for p in _CRED_ASK:
        if p in body:
            raise ValueError(f"Email asks the recipient for credentials: {p!r} (G2)")
    for url in scan.urls:
        low = url.strip().lower()
        if low.startswith(("mailto:", "tel:", "cid:", "#")):
            continue
        if not low.startswith("https://"):
            raise ValueError(f"Email links/assets must be absolute https: {url!r} (G3)")
        host = urlparse(low).hostname or ""
        if not _host_ok(host) or urlparse(low).username is not None:
            raise ValueError(f"Shortened, numeric-host or credential-bearing URL: {url!r} (G3)")
    for href, text in scan.anchors:
        real = urlparse(href.strip().lower()).hostname or ""
        if not real:
            continue
        for m in _HOSTISH.finditer(text):
            if not _same_site(m.group(1).lower(), real):
                raise ValueError(f"Anchor text {m.group(1)!r} != real link host {real!r} (G3)")


async def send_email(*, to: str, subject: str, html: str, reply_to: str = None) -> str:
    """Send one email. Returns provider id; raises on failure (caller records status)."""
    _assert_safe_email(subject, html)
    payload = {"to": [to], "subject": subject, "html": html, "from_name": os.environ["EMAIL_FROM_NAME"]}
    rt = reply_to or os.environ.get("EMAIL_REPLY_TO")
    if rt:
        payload["contact_email"] = rt
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(f"{EMAIL_BASE_URL}/api/v1/email/send",
                                 headers={"X-Email-Key": os.environ["EMERGENT_EMAIL_KEY"]}, json=payload)
    if resp.status_code >= 400:
        try:
            info = resp.json()
        except ValueError:
            info = {}
        if info.get("code") in ("insufficient_credits", "integration_disabled", "daily_limit_reached"):
            logger.warning("Email paused: %s (%s): %s", info.get("code"), resp.status_code, info.get("message", ""))
        raise RuntimeError(f"email send failed {resp.status_code} {info.get('code', '')}".strip())
    return resp.json().get("id")


# ---------- Server-side templates (no caller-supplied markup) ----------
def _site():
    return os.environ["SITE_URL"].rstrip("/")


def _wrap(heading: str, body_html: str) -> str:
    site, brand = _site(), escape(os.environ["EMAIL_FROM_NAME"])
    return (
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0b0f14;padding:32px 0">'
        '<tr><td align="center"><table role="presentation" width="560" cellpadding="0" cellspacing="0" '
        'style="background:#11161d;border:1px solid #1f2937;border-radius:14px;font-family:Arial,Helvetica,sans-serif;color:#e5e7eb">'
        f'<tr><td style="padding:28px 32px 8px"><span style="font-size:13px;letter-spacing:3px;color:#22d3ee;font-weight:bold">{brand}</span></td></tr>'
        f'<tr><td style="padding:8px 32px 0"><h1 style="margin:0;font-size:22px;line-height:1.3;color:#ffffff">{heading}</h1></td></tr>'
        f'<tr><td style="padding:16px 32px 8px;font-size:15px;line-height:1.6;color:#cbd5e1">{body_html}</td></tr>'
        f'<tr><td style="padding:8px 32px 28px"><a href="{site}/latest" style="display:inline-block;background:#22d3ee;color:#0b0f14;'
        'text-decoration:none;font-weight:bold;padding:11px 20px;border-radius:999px;font-size:14px">Explore the latest discoveries</a></td></tr>'
        f'<tr><td style="padding:16px 32px;border-top:1px solid #1f2937;font-size:12px;color:#6b7280">Sent by {brand} — '
        'Discover what changed. Understand why. See what\'s next. We never ask for passwords or payment details by email.</td></tr>'
        '</table></td></tr></table>'
    )


def newsletter_welcome():
    subject = f"You're subscribed to {os.environ['EMAIL_FROM_NAME']}"
    body = ("<p>Thanks for subscribing. You'll receive a concise digest of the most important science and "
            "technology developments — what changed, why it matters, and what comes next.</p>"
            "<p>Every summary links to the original research and credits its source.</p>")
    return subject, _wrap("Welcome to the signal.", body)


def contact_autoreply(name: str):
    first = escape((name or "").strip().split(" ")[0][:40]) or "there"
    subject = f"We received your message — {os.environ['EMAIL_FROM_NAME']}"
    body = (f"<p>Hi {first},</p><p>Thanks for reaching out. Our team has received your message and will "
            "get back to you as soon as possible, usually within two working days.</p>")
    return subject, _wrap("Message received.", body)


def contact_notification(msg: dict):
    subject = f"New contact message: {msg['reason'][:60]}"
    body = (f"<p><strong>From:</strong> {escape(msg['name'][:120])} &lt;{escape(msg['email'])}&gt;<br>"
            f"<strong>Reason:</strong> {escape(msg['reason'][:120])}</p>"
            f"<p style=\"white-space:pre-wrap;background:#0b0f14;padding:14px;border-radius:8px\">{escape(msg['message'][:5000])}</p>"
            "<p>Reply directly to this email to respond to the sender.</p>")
    return subject, _wrap("New message via the contact form", body)


async def deliver(db, collection: str, doc_id: str, field: str, to: str, subject: str, html: str, reply_to: str = None):
    """Background task: send and record delivery status on the stored record."""
    try:
        eid = await send_email(to=to, subject=subject, html=html, reply_to=reply_to)
        status = {"status": "sent", "id": eid}
    except Exception as e:
        logger.error("Email %s for %s failed: %s", field, doc_id, e)
        status = {"status": "failed", "error": str(e)[:200]}
    await db[collection].update_one({"id": doc_id}, {"$set": {field: status}})
