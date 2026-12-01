"""HTTP routes of the mobile-style web app (ADR 0052). Every page except the login screen needs a session (guest or
signed-in); the data shown is derived values only. `/v1/*` keeps its own API-key rules."""

import json
import logging
import re
import secrets
import struct
import time
import unicodedata
import zlib
from dataclasses import replace
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI, Request
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    JSONResponse,
    PlainTextResponse,
    RedirectResponse,
    Response,
)

from src.dashboard.viewmodel import intel_section

from . import auth, pages, plans, session
from .brand import APP_NAME
from .i18n import LANG_COOKIE, translate_html
from .logos import LogoIndex
from .store import UserStore

log = logging.getLogger(__name__)
ASSETS = Path(__file__).resolve().parent / "assets"


@lru_cache(maxsize=4)
def icon_png(size: int) -> bytes:
    """A plain green app icon with a white ball (no third-party artwork), generated with the standard library."""
    cx = cy = size / 2
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 / size
            if d < 0.30:
                px = (255, 255, 255) if not (0.10 < d < 0.13) else (0, 122, 61)
            else:
                px = (0, 166, 81)
            rows += bytes(px)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
        + chunk(b"IEND", b"")
    )


MANIFEST = {
    "name": APP_NAME, "short_name": APP_NAME, "start_url": "/", "display": "standalone",
    "background_color": "#00a651", "theme_color": "#00a651", "lang": "tr",
    "icons": [
        {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},  # ADR 0098: full-bleed green, the ball inside the safe zone
    ],
}  # fmt: skip
SW = "self.addEventListener('install',e=>self.skipWaiting());self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));self.addEventListener('fetch',()=>{});"


async def _form(request: Request) -> dict[str, str]:
    """application/x-www-form-urlencoded body as a dict (no python-multipart dependency)."""
    from urllib.parse import parse_qs

    raw = (await request.body())[:4096].decode("utf-8", "ignore")
    return {k: v[0] for k, v in parse_qs(raw).items()}


def image_type(f: Path) -> str:
    return "image/svg+xml" if f.suffix == ".svg" else "image/png"


# A third-party SVG opened directly on our origin could run script: never let it (sandboxed, no sniffing).
IMAGE_HEADERS = {
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; sandbox",
    "X-Content-Type-Options": "nosniff",
}


def image_response(f: Path | None) -> Response:
    return (
        FileResponse(f, media_type=image_type(f), headers=IMAGE_HEADERS) if f else Response(status_code=404)
    )


_HOST = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?(:\d{1,5})?$")


def public_base(host: str | None) -> str | None:
    """`https://host` (http for localhost) when the Host header looks like a hostname; None for anything else, so a forged
    header can never put markup or another scheme into the sitemap or the link-preview tags."""
    if not host or len(host) > 255 or not _HOST.match(host):
        return None
    return f"{'http' if host.startswith(('localhost', '127.0.0.1')) else 'https'}://{host}"


def register(app: FastAPI, service, root, now_fn) -> None:
    logos = LogoIndex(root)
    store = UserStore(root)

    def upcoming() -> list[dict]:
        return intel_section(root, now_fn())

    def user_of(request: Request):
        return session.verify(request.cookies.get(session.COOKIE))

    def set_session(r: Response, user: session.User, expires_at: int | None = None) -> Response:
        """The one place a session cookie is written: HttpOnly, SameSite=Lax, Secure added behind HTTPS (middleware below).
        `expires_at` keeps an existing expiry (legacy cookie upgrade), so re-issuing never extends a session."""
        value = session.sign(user, expires_at=expires_at)
        max_age = session.MAX_AGE if expires_at is None else max(int(expires_at - time.time()), 0)
        r.set_cookie(session.COOKIE, value, max_age=max_age, httponly=True, samesite="lax")
        return r

    def start(user: session.User, target: str = "/"):
        return set_session(RedirectResponse(target, 303), user)

    def full(u: session.User) -> session.User:
        """The session user with the display name / e-mail from the store (ADR 0099: the cookie carries neither)."""
        if u.provider == "guest":
            return replace(u, name="Misafir", email=None)
        prof = store.profile(u.uid)
        return replace(u, name=prof[0], email=prof[1]) if prof else replace(u, name="Kullanıcı", email=None)

    def plan_of(u) -> str:
        return plans.effective_plan(full(u).email, store.plan(u.uid))

    last_purge = {"t": 0.0}

    def purge_guests_now_and_then() -> None:
        """ADR 0099: delete unreachable guest data at most every 6 hours per process, piggy-backed on guest sign-in
        (the host has no scheduler). Idempotent; a store failure is logged (no personal data) and never blocks sign-in."""
        if time.time() - last_purge["t"] < 6 * 3600:
            return
        last_purge["t"] = time.time()
        try:
            res = store.purge_expired_guests()
            log.info("guest retention: removed %s guest rows, %s favourites", res["users"], res["favorites"])
        except Exception as exc:  # noqa: BLE001 - reported, sign-in continues
            log.warning("guest retention purge failed: %s", type(exc).__name__)

    def guarded(request: Request):
        """(user, redirect): the redirect goes to the login screen when there is no valid session."""
        u = user_of(request)
        # ADR 0098 amendment: the app's start URL carries ?app=android; keep it so the login page can mark the tab as the app
        login = "/giris?app=android" if request.query_params.get("app") == "android" else "/giris"
        return (u, None) if u else (None, RedirectResponse(login, 303))

    # ------------------------------------------------------------------ app shell and assets (public)
    @app.get("/manifest.webmanifest", include_in_schema=False)
    def manifest():
        return Response(json.dumps(MANIFEST), media_type="application/manifest+json")

    @app.get("/sw.js", include_in_schema=False)
    def sw():
        return Response(SW, media_type="application/javascript")

    def brand_icon(name: str, fallback: int) -> Response:
        """The owner's app icon (src/web/assets, 2026-12-01); the generated ball icon only if the file is missing."""
        f = ASSETS / name
        return Response(f.read_bytes() if f.is_file() else icon_png(fallback), media_type="image/png")

    @app.get("/favicon.ico", include_in_schema=False)
    def favicon():
        return brand_icon("icon-192.png", 192)

    @app.get("/icon-maskable-512.png", include_in_schema=False)
    def icon_maskable():
        return brand_icon("icon-maskable-512.png", 512)  # logo at 72 % of the width: inside the 80 % safe zone of a maskable icon

    @app.get("/.well-known/assetlinks.json", include_in_schema=False)
    def assetlinks():
        """Digital Asset Links for the Android app (ADR 0098): the site vouches for the app signed with these certificates, so it opens full screen."""
        import yaml

        cfg = yaml.safe_load((Path(__file__).resolve().parents[2] / "configs" / "android" / "assetlinks.yaml").read_text(encoding="utf-8"))
        fps = [f for f in cfg["fingerprints"].values() if f]
        body = [{"relation": ["delegate_permission/common.handle_all_urls"], "target": {"namespace": "android_app", "package_name": cfg["package_name"], "sha256_cert_fingerprints": fps}}]
        return Response(json.dumps(body), media_type="application/json")

    @app.get("/icon-{size}.png", include_in_schema=False)
    def icon(size: int):
        if size not in (192, 512):
            return Response(status_code=404)
        return brand_icon(f"icon-{size}.png", size)

    @app.get("/logo/team/{team_id}", include_in_schema=False)
    def team_logo(team_id: str):
        f = logos.team(team_id)
        return image_response(f)

    @app.get("/logo/league/{key}", include_in_schema=False)
    def league_logo(key: str):
        f = logos.league(key)
        return image_response(f)

    # ------------------------------------------------------------------------------------------ sign-in
    @app.get("/giris", response_class=HTMLResponse, include_in_schema=False)
    def login(request: Request):
        if user_of(request):
            return RedirectResponse("/", 303)
        return pages.login_page(auth.provider_status(), auth.google_client_id(), auth.apple_client_id())

    @app.post("/giris/misafir", include_in_schema=False)
    def guest():
        user = session.User("guest", uid=f"guest:{secrets.token_hex(8)}")
        store.touch(user.uid, user.provider, "Misafir", None)
        purge_guests_now_and_then()
        return start(user)

    @app.post("/giris/google", include_in_schema=False)
    async def google(request: Request):
        try:
            token = (await request.json()).get("credential", "")
        except ValueError:
            token = ""
        user = auth.verify_google(token)
        if user is None:
            return JSONResponse({"error": "invalid google credential"}, 401)
        store.touch(user.uid, user.provider, user.name, user.email)
        purge_guests_now_and_then()
        return set_session(JSONResponse({"ok": True}), session.User(user.provider, uid=user.uid))

    @app.post("/giris/apple", include_in_schema=False)
    async def apple(request: Request):
        try:
            token = (await request.json()).get("id_token", "")
        except ValueError:
            token = ""
        user = auth.verify_apple(token)
        if user is None:
            return JSONResponse({"error": "invalid apple credential"}, 401)
        store.touch(user.uid, user.provider, user.name, user.email)
        purge_guests_now_and_then()
        return set_session(JSONResponse({"ok": True}), session.User(user.provider, uid=user.uid))

    @app.post("/cikis", include_in_schema=False)
    def logout():
        r = RedirectResponse("/giris", 303)
        r.delete_cookie(session.COOKIE)
        return r

    # ------------------------------------------------------------------------------------------ language
    @app.middleware("http")
    async def upgrade_legacy_session(request: Request, call_next):
        """ADR 0099: a valid cookie issued before ADR 0099 still carries the name and e-mail; re-issue it without them and
        with the SAME expiry. Registered before `secure_cookies`, so the re-issued cookie also gets Secure behind HTTPS."""
        resp = await call_next(request)
        legacy = session.needs_upgrade(request.cookies.get(session.COOKIE))
        if legacy and not any(
            k.lower() == b"set-cookie" and v.startswith(session.COOKIE.encode() + b"=") for k, v in resp.raw_headers
        ):
            set_session(resp, *legacy)
        return resp

    @app.middleware("http")
    async def secure_cookies(request: Request, call_next):
        """Behind HTTPS (directly or through a proxy that sets X-Forwarded-Proto) every cookie we set is marked Secure."""
        resp = await call_next(request)
        if request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https":
            resp.raw_headers = [
                (k, v + b"; Secure" if k.lower() == b"set-cookie" and b"secure" not in v.lower() else v)
                for k, v in resp.raw_headers
            ]
        return resp

    @app.middleware("http")
    async def english_ui(request: Request, call_next):
        resp = await call_next(request)
        if (
            request.cookies.get(LANG_COOKIE) == "en"
            and not request.url.path.startswith("/v1")
            and resp.headers.get("content-type", "").startswith("text/html")
        ):
            body = b"".join([chunk async for chunk in resp.body_iterator])
            html = translate_html(body.decode("utf-8")).encode("utf-8")
            out = Response(html, status_code=resp.status_code, media_type="text/html")
            out.raw_headers = [
                (k, v) for k, v in resp.raw_headers if k.lower() not in (b"content-length", b"content-type")
            ] + [
                (b"content-length", str(len(html)).encode()),
                (b"content-type", b"text/html; charset=utf-8"),
            ]
            return out
        return resp

    @app.get("/dil/{lang}", include_in_schema=False)
    def set_language(request: Request, lang: str):
        back = urlparse(request.headers.get("referer", "")).path or "/"
        r = RedirectResponse(
            back
            if back.startswith("/") and not back.startswith("//") and not back.startswith("/dil/")
            else "/",
            303,
        )
        r.set_cookie(LANG_COOKIE, "en" if lang == "en" else "tr", max_age=365 * 24 * 3600, samesite="lax")
        return r

    # ----------------------------------------------------------------------------------------- pages
    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def home(request: Request):
        u, redirect = guarded(request)
        return redirect or pages.home_page(full(u).name, upcoming(), now_fn(), logos, store.favorites(u.uid))

    @app.get("/ligler", response_class=HTMLResponse, include_in_schema=False)
    def leagues(request: Request):
        _, redirect = guarded(request)
        return redirect or pages.leagues_page(upcoming(), now_fn(), logos)

    @app.get("/lig/{key}", response_class=HTMLResponse, include_in_schema=False)
    def league(request: Request, key: str, hafta: str = "bu"):
        _, redirect = guarded(request)
        if redirect:
            return redirect
        if key not in pages.LEAGUES:
            return HTMLResponse(pages.not_found("Böyle bir lig yok."), 404)
        return pages.league_page(
            key, upcoming(), hafta if hafta in ("bu", "gelecek", "hepsi") else "bu", now_fn(), logos
        )

    @app.get("/mac/{fixture_id}", response_class=HTMLResponse, include_in_schema=False)
    def match(request: Request, fixture_id: str):
        u, redirect = guarded(request)
        if redirect:
            return redirect
        found = next((i for i in upcoming() if i["fixture_id"] == fixture_id), None)
        if found is None:
            return HTMLResponse(
                pages.not_found("Bu maç için tahmin bulunamadı (bitmiş ya da henüz yayınlanmamış olabilir)."),
                404,
            )
        picks = [p for p in service.value_picks()["picks"] if p["fixture_id"] == fixture_id]
        from src.uncertainty.serving import block, load

        found = {**found, "uncertainty": block(found, load(root))}  # ADR 0095
        if (found.get("uncertainty") or {}).get("abstain"):
            picks = []  # ADR 0095: an abstaining forecast shows no value suggestion
        from src.markets.injuries import latest_for
        from src.markets.lineups import latest_for as lineups_for
        from src.stages.view import stages_for

        injuries = latest_for(
            root, found["home_team_id"], found["away_team_id"], datetime.fromisoformat(found["kickoff_utc"])
        )
        from src.dashboard.viewmodel import _names
        from src.markets.people import people_for

        people = people_for(
            root, found["home_team_id"], found["away_team_id"], datetime.fromisoformat(found["kickoff_utc"])
        )
        return pages.match_page(
            found,
            picks,
            logos,
            store.favorites(u.uid),
            injuries,
            people,
            _names(root),
            locked=plans.locked_tabs(plan_of(u)),
            exp_status=service.track_record().get("experimental"),
            lineups=lineups_for(root, found["home_team_id"], found["away_team_id"], datetime.fromisoformat(found["kickoff_utc"])),
            stages=stages_for(root, fixture_id),
        )

    @app.get("/tavsiyeler", response_class=HTMLResponse, include_in_schema=False)
    def tips(request: Request):
        u, redirect = guarded(request)
        if redirect:
            return redirect
        names = {i["fixture_id"]: (i["home"], i["away"]) for i in upcoming()}
        return pages.tips_page(plans.filter_tips(service.tips(0.55), plan_of(u)), names)

    @app.get("/profil", response_class=HTMLResponse, include_in_schema=False)
    def profile(request: Request):
        u, redirect = guarded(request)
        return redirect or pages.profile_page(full(u), plan_of(u))

    @app.get("/basari-kaydi", response_class=HTMLResponse, include_in_schema=False)
    def track(request: Request):
        _, redirect = guarded(request)
        return redirect or pages.track_page(service.track_record())

    @app.get("/durum", response_class=HTMLResponse, include_in_schema=False)
    def status(request: Request):
        """Hizmet durumu (ADR 0097): public, like any status page; it shows only operational indicators."""
        p = root / "artifacts" / "markets" / "slo.json"
        try:
            slo = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
        except (OSError, ValueError):
            slo = None
        return pages.status_page(slo)

    def site_base(request: Request) -> str | None:
        return public_base(request.headers.get("host") or request.url.netloc)

    @app.middleware("http")
    async def remember_request_url(request: Request, call_next):
        """Lets pages.meta_tags build absolute link-preview URLs without threading the request through every page."""
        base = site_base(request)
        token = pages.REQUEST_URL.set((base, request.url.path) if base else None)
        try:
            return await call_next(request)
        finally:
            pages.REQUEST_URL.reset(token)

    @app.get("/robots.txt", response_class=PlainTextResponse, include_in_schema=False)
    def robots(request: Request):
        """Public pages may be indexed; account, API and signed-in routes may not."""
        disallow = ("/v1/", "/giris/", "/profil", "/favori", "/favoriler", "/hesabi-sil", "/cikis")
        base = site_base(request)
        lines = ["User-agent: *", *[f"Disallow: {p}" for p in disallow]]
        if base:
            lines.append(f"Sitemap: {base}/sitemap.xml")
        return "\n".join(lines) + "\n"

    @app.get("/sitemap.xml", include_in_schema=False)
    def sitemap(request: Request):
        base = site_base(request)
        if not base:
            return Response(status_code=400)
        urls = "".join(
            f"<url><loc>{base}{p}</loc></url>" for p in ("/giris", "/gizlilik", "/kosullar", "/hesap-silme", "/sunum")
        )
        xml = f"<?xml version='1.0' encoding='UTF-8'?><urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>{urls}</urlset>"
        return Response(xml, media_type="application/xml")

    @app.get("/gizlilik", response_class=HTMLResponse, include_in_schema=False)
    def privacy():  # public on purpose: an OAuth consent screen needs a reachable policy URL
        return pages.legal_page("privacy")

    @app.get("/kosullar", response_class=HTMLResponse, include_in_schema=False)
    def terms():
        return pages.legal_page("terms")

    @app.get("/hesap-silme", response_class=HTMLResponse, include_in_schema=False)
    def account_deletion():  # public on purpose: Google Play asks for a deletion page reachable without the app (ADR 0099)
        return pages.deletion_page()

    @app.get("/hakkinda", response_class=HTMLResponse, include_in_schema=False)
    def about(request: Request):
        _, redirect = guarded(request)
        return redirect or pages.about_page()

    # --------------------------------------------------------------- favourites, search, account, summary
    def team_names() -> dict[str, str]:
        out: dict[str, str] = {}
        for i in upcoming():
            out[i["home_team_id"]], out[i["away_team_id"]] = i["home"], i["away"]
        return out

    @app.get("/favoriler", response_class=HTMLResponse, include_in_schema=False)
    def favorites(request: Request):
        u, redirect = guarded(request)
        if redirect:
            return redirect
        favs = store.favorites(u.uid)
        names = team_names()
        mine = [i for i in upcoming() if i["home_team_id"] in favs or i["away_team_id"] in favs]
        return pages.favorites_page(
            mine, [(t, names.get(t, t.split("_", 1)[-1].replace("_", " ").title())) for t in favs], logos
        )

    @app.post("/favori/{team_id}", include_in_schema=False)
    def toggle_favorite(request: Request, team_id: str, next: str = "/favoriler"):
        u, redirect = guarded(request)
        if redirect:
            return redirect
        if team_id.count("_") >= 1 and len(team_id) < 80:
            store.toggle(u.uid, team_id)
        return RedirectResponse(
            next if next.startswith("/") and not next.startswith("//") else "/favoriler", 303
        )

    @app.get("/ara", response_class=HTMLResponse, include_in_schema=False)
    def search(request: Request, q: str = ""):
        _, redirect = guarded(request)
        if redirect:
            return redirect
        key = _norm(q)
        hits = (
            [i for i in upcoming() if key and (key in _norm(i["home"]) or key in _norm(i["away"]))]
            if len(q) <= 60
            else []
        )
        return pages.search_page(q[:60], hits, logos)

    @app.post("/hesabi-sil", include_in_schema=False)
    def delete_account(request: Request):
        u, redirect = guarded(request)
        if redirect:
            return redirect
        # Only the signed-in session can delete, and only its own id. SameSite=Lax already keeps the cookie off cross-site
        # POSTs; a foreign Origin is refused as well (defence in depth, ADR 0099).
        origin = request.headers.get("origin")
        if origin and urlparse(origin).netloc != request.headers.get("host", ""):
            return PlainTextResponse("cross-site request refused", 403)
        store.delete_user(u.uid)
        r = RedirectResponse("/giris", 303)
        r.delete_cookie(session.COOKIE)
        return r

    @app.get("/sunum", response_class=HTMLResponse, include_in_schema=False)
    def summary():
        return pages.sunum_page()  # public: easy to show to someone without signing in


def _norm(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.casefold().replace("ı", "i")).encode("ascii", "ignore").decode()
    return "".join(c for c in t if c.isalnum() or c == " ").strip()
