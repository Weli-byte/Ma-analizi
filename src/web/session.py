"""Signed, expiring session cookie (ADR 0052, ADR 0099). Stateless: the cookie carries a small JSON payload and an
HMAC-SHA256 signature made with `FORECAST_SESSION_SECRET` (a random per-process secret is used when it is not set, so
sessions end when the server restarts).

Payload (ADR 0099): provider, the stable user id and the expiry. Nothing else: the display name and the e-mail address
live only in the user store and are looked up when a page needs them, so a copied or logged cookie reveals no name or
e-mail. No password or provider token is ever stored. Cookies issued before ADR 0099 also carried the name and e-mail;
they are still accepted (those fields are ignored) and `needs_upgrade` lets the app re-issue them in the new form with
the SAME expiry, so an upgrade never extends a session."""

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from dataclasses import dataclass

COOKIE = "mt_session"
MAX_AGE = 30 * 24 * 3600
_FALLBACK = secrets.token_bytes(32)
_LEGACY_KEYS = ("n", "e")  # display name / e-mail: written by cookies issued before ADR 0099


@dataclass(frozen=True)
class User:
    provider: str  # guest | google | apple
    name: str = ""  # NOT carried in the cookie: filled from the user store when a page needs it
    email: str | None = None  # likewise never in the cookie
    uid: str = ""  # stable id: random for guests, provider:subject for signed-in users


def _secret() -> bytes:
    s = os.environ.get("FORECAST_SESSION_SECRET")
    return s.encode() if s else _FALLBACK


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def sign(user: User, now: float | None = None, expires_at: int | None = None) -> str:
    """A cookie value for `user`. `expires_at` keeps an existing expiry (used when re-issuing a legacy cookie)."""
    exp = expires_at if expires_at is not None else int((now or time.time()) + MAX_AGE)
    payload = _b64(json.dumps({"p": user.provider, "u": user.uid, "x": exp}).encode())
    return f"{payload}.{_b64(hmac.new(_secret(), payload.encode(), hashlib.sha256).digest())}"


def _claims(token: str | None, now: float | None = None) -> dict | None:
    """The verified payload, or None for a missing, malformed, tampered or expired cookie."""
    if not token or "." not in token:
        return None
    payload, sig = token.rsplit(".", 1)
    good = _b64(hmac.new(_secret(), payload.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, good):
        return None
    try:
        d = json.loads(_unb64(payload))
    except ValueError:
        return None
    if not isinstance(d, dict) or not isinstance(d.get("x"), int) or d["x"] < (now or time.time()):
        return None
    if not isinstance(d.get("p"), str) or not isinstance(d.get("u", ""), str):
        return None
    return d


def verify(token: str | None, now: float | None = None) -> User | None:
    """The user (provider and id only), or None for a missing, malformed, tampered or expired cookie."""
    d = _claims(token, now)
    return None if d is None else User(d["p"], uid=d.get("u", ""))


def needs_upgrade(token: str | None, now: float | None = None) -> tuple[User, int] | None:
    """(user, original expiry) when `token` is a VALID cookie that still carries a name or e-mail; otherwise None."""
    d = _claims(token, now)
    if d is None or not any(k in d for k in _LEGACY_KEYS):
        return None
    return User(d["p"], uid=d.get("u", "")), d["x"]
