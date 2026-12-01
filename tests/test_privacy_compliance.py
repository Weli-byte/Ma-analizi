"""ADR 0099: session cookie without personal data, guest-data retention, the public account-deletion page and legal
texts that match what the code actually stores."""

import base64
import hashlib
import hmac
import json
import re
import shutil
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api.app import create_app
from src.web import pages, session
from src.web.i18n import translate_html
from src.web.session import User
from src.web.store import GUEST_RETENTION_DAYS, UserStore

ROOT = Path(__file__).resolve().parents[1]


def _client(tmp_path) -> TestClient:
    shutil.copytree(ROOT / "configs", tmp_path / "configs")
    return TestClient(create_app(tmp_path, keys=[]), follow_redirects=False)


def _payload(token: str) -> dict:
    p = token.rsplit(".", 1)[0]
    return json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4)))


def _legacy_token(d: dict) -> str:
    """A cookie in the pre-ADR-0099 format (name and e-mail inside), signed with the current secret."""
    p = base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()
    sig = base64.urlsafe_b64encode(hmac.new(session._secret(), p.encode(), hashlib.sha256).digest()).rstrip(
        b"="
    )
    return f"{p}.{sig.decode()}"


def _set_cookie_headers(resp) -> list[str]:
    return [v for k, v in resp.headers.multi_items() if k.lower() == "set-cookie"]


# ----------------------------------------------------------------------------------------------- session cookie
def test_the_cookie_carries_only_provider_id_and_expiry():
    token = session.sign(User("google", "Veli", "v@example.com", "google:1"), now=1000.0)
    assert set(_payload(token)) == {"p", "u", "x"}
    assert "v@example.com" not in json.dumps(_payload(token)) and "Veli" not in json.dumps(_payload(token))
    assert session.verify(token, now=1001.0) == User("google", uid="google:1")
    assert session.verify(token, now=1000.0 + session.MAX_AGE + 1) is None
    assert session.needs_upgrade(token, now=1001.0) is None  # already in the new form


def test_a_legacy_cookie_is_accepted_and_reissued_without_personal_data_and_with_the_same_expiry(tmp_path):
    c = _client(tmp_path)
    exp = int(time.time()) + 3600  # one hour left
    legacy = _legacy_token({"p": "guest", "n": "Misafir", "e": None, "u": "guest:abc", "x": exp})
    assert session.verify(legacy) == User("guest", uid="guest:abc")
    assert session.needs_upgrade(legacy) == (User("guest", uid="guest:abc"), exp)
    c.cookies.set(session.COOKIE, legacy)
    r = c.get("/", headers={"x-forwarded-proto": "https"})
    (hdr,) = [h for h in _set_cookie_headers(r) if h.startswith(session.COOKIE + "=")]
    new = hdr.split(";", 1)[0].split("=", 1)[1].strip('"')
    assert _payload(new) == {
        "p": "guest",
        "u": "guest:abc",
        "x": exp,
    }  # same id, same expiry, nothing personal
    max_age = int(re.search(r"Max-Age=(\d+)", hdr).group(1))
    assert 3500 <= max_age <= 3600  # never extended
    assert "HttpOnly" in hdr and "Secure" in hdr and "samesite=lax" in hdr.lower()


def test_a_tampered_or_expired_legacy_cookie_is_neither_accepted_nor_upgraded():
    exp = int(time.time()) + 3600
    good = _legacy_token({"p": "google", "n": "V", "e": "v@example.com", "u": "google:1", "x": exp})
    payload, sig = good.rsplit(".", 1)
    forged = _legacy_token({"p": "google", "n": "V", "e": "v@example.com", "u": "google:2", "x": exp}).rsplit(
        ".", 1
    )[0]
    assert session.verify(forged + "." + sig) is None and session.needs_upgrade(forged + "." + sig) is None
    old = _legacy_token(
        {"p": "google", "n": "V", "e": "v@example.com", "u": "google:1", "x": int(time.time()) - 1}
    )
    assert session.verify(old) is None and session.needs_upgrade(old) is None
    assert (
        session.verify(_legacy_token({"p": "google", "u": "google:1", "x": "never"})) is None
    )  # malformed expiry


def test_session_cookie_flags_behind_https(tmp_path):
    c = _client(tmp_path)
    r = c.post("/giris/misafir", headers={"x-forwarded-proto": "https"})
    (hdr,) = [h for h in _set_cookie_headers(r) if h.startswith(session.COOKIE + "=")]
    assert "HttpOnly" in hdr and "Secure" in hdr and "samesite=lax" in hdr.lower()
    assert f"Max-Age={session.MAX_AGE}" in hdr


def test_name_and_email_come_from_the_store_not_the_cookie(tmp_path, monkeypatch):
    from src.web import auth

    monkeypatch.setattr(
        auth, "verify_google", lambda tok: User("google", "Veli Test", "v@example.com", "google:42")
    )
    c = _client(tmp_path)
    r = c.post("/giris/google", json={"credential": "x"})
    assert r.status_code == 200
    assert "v@example.com" not in json.dumps(_payload(c.cookies[session.COOKIE]))
    prof = c.get("/profil").text
    assert "Veli Test" in prof and "v@example.com" in prof
    assert "Veli Test" in c.get("/").text


# ---------------------------------------------------------------------------------------------- guest retention
def _put(st: UserStore, uid: str, provider: str, seen: datetime, favs: list[tuple[str, datetime]]):
    st._run(
        [
            (
                "INSERT INTO users(uid, provider, name, email, created_at, last_seen) VALUES(?,?,?,?,?,?)",
                (uid, provider, "x", None, seen.isoformat(), seen.isoformat()),
            )
        ]
        + [
            ("INSERT INTO favorites(uid, team_id, added_at) VALUES(?,?,?)", (uid, t, at.isoformat()))
            for t, at in favs
        ]
    )


def test_retention_outlives_the_guest_cookie_and_matches_the_published_text():
    assert GUEST_RETENTION_DAYS * 86400 > session.MAX_AGE
    assert pages.GUEST_DATA_DAYS == GUEST_RETENTION_DAYS
    for kind in ("privacy", "deletion"):
        assert f"{GUEST_RETENTION_DAYS} gün" in pages.legal_page(kind)


def test_purge_removes_only_unreachable_guest_data_and_is_idempotent(tmp_path):
    st = UserStore(tmp_path)
    now = datetime(2026, 12, 1, tzinfo=UTC)
    old, recent = now - timedelta(days=GUEST_RETENTION_DAYS + 1), now - timedelta(days=2)
    _put(st, "guest:old", "guest", old, [("ENG_arsenal", old)])
    _put(st, "guest:new", "guest", recent, [("ENG_chelsea", recent)])
    _put(st, "google:1", "google", old, [("ESP_barcelona", old)])  # signed-in: kept until the user deletes it
    st._run(
        [
            (
                "INSERT INTO favorites(uid, team_id, added_at) VALUES(?,?,?)",
                ("guest:orphan", "ITA_milan", old.isoformat()),
            )
        ]
    )
    st._run(
        [
            (
                "INSERT INTO favorites(uid, team_id, added_at) VALUES(?,?,?)",
                ("guest:live", "GER_bayern", recent.isoformat()),
            )
        ]
    )
    res = st.purge_expired_guests(now)
    assert res["users"] == 1 and res["favorites"] == 2
    assert st.favorites("guest:old") == [] and st.profile("guest:old") is None
    assert st.favorites("guest:orphan") == []
    assert st.favorites("guest:new") == ["ENG_chelsea"] and st.profile("guest:new") is not None
    assert st.favorites("guest:live") == [
        "GER_bayern"
    ]  # a recent favourite is never removed, even without a row
    assert st.favorites("google:1") == ["ESP_barcelona"] and st.profile("google:1") == ("x", None)
    again = st.purge_expired_guests(now)
    assert again["users"] == 0 and again["favorites"] == 0


def test_a_failing_purge_never_blocks_guest_sign_in(tmp_path, monkeypatch):
    def boom(self, now=None):
        raise RuntimeError("store down")

    monkeypatch.setattr(UserStore, "purge_expired_guests", boom)
    c = _client(tmp_path)
    r = c.post("/giris/misafir")
    assert r.status_code == 303 and session.COOKIE in r.cookies


# --------------------------------------------------------------------------------------------- deletion
def test_deletion_page_is_public_complete_and_linked(tmp_path):
    c = _client(tmp_path)
    r = c.get("/hesap-silme")  # no session
    assert r.status_code == 200
    t = r.text
    for needle in (
        "Verilerimi sil",
        "30 gün",
        "app.welliddia.tahmin",
        "veliparlak84@gmail.com",
        "Neler silinir?",
        "Neler kalabilir?",
        "myaccount.google.com/permissions",
        "Misafir hesapları",
    ):
        assert needle in t, needle
    assert "/hesap-silme" in c.get("/gizlilik").text and "/hesap-silme" in c.get("/giris").text
    assert "/hesap-silme" in c.get("/sitemap.xml", headers={"host": "example.com"}).text
    c.post("/giris/misafir")
    assert "/hesap-silme" in c.get("/profil").text


def test_deletion_is_own_account_only_and_refuses_a_foreign_origin(tmp_path):
    c1, c2 = _client(tmp_path / "a"), None
    app = c1.app
    c2 = TestClient(app, follow_redirects=False)
    c1.post("/giris/misafir")
    c2.post("/giris/misafir")
    c1.post("/favori/ENG_arsenal")
    c2.post("/favori/ESP_barcelona")
    r = c1.post("/hesabi-sil", headers={"origin": "https://evil.example"})
    assert r.status_code == 403 and "Arsenal" in c1.get("/favoriler").text  # nothing deleted
    r = c1.post("/hesabi-sil", headers={"origin": "http://testserver"})
    assert r.status_code == 303 and r.headers["location"] == "/giris"
    assert "Barcelona" in c2.get("/favoriler").text  # the other user's data is untouched
    assert TestClient(app, follow_redirects=False).post("/hesabi-sil").status_code == 303  # no session: login


# ------------------------------------------------------------------------------------------------- legal texts
@pytest.mark.parametrize("kind", ["privacy", "terms", "deletion"])
def test_legal_texts_are_final_and_fully_translated(kind):
    html = pages.legal_page(kind)
    assert "taslak" not in html.lower() and "Son güncelleme" in html
    en = translate_html(html).split("<div class='card'>", 1)[1]
    text = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", "\n", en, flags=re.S)
    leftovers = [
        ln
        for ln in text.split("\n")
        if re.search("[çğıöşüÇĞİÖŞÜ]", ln.replace("Türkiye", "").replace("Türkçe", ""))
    ]
    assert leftovers == []


def test_privacy_text_matches_what_the_code_stores():
    t = pages.legal_page("privacy")
    assert "maçların" not in t and "Maç favorisi diye bir veri tutulmaz" in t
    for needle in (
        "misafir kimliği",
        "son giriş zamanı",
        "plan bilgisi",
        "IP adresin",
        "Vercel",
        "Washington",
        "Turso",
        "mt_session",
        "HttpOnly",
        "sessionStorage",
        "Google",
    ):
        assert needle in t, needle
    for absent in ("Apple", "telefon numara", "analitik kullanıyoruz"):
        assert absent not in t, absent
