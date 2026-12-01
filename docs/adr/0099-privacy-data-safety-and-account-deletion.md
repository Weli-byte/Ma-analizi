# ADR 0099 — Privacy texts that match the code, session cookie without personal data, guest retention, account deletion page (2026-12-01)

Owner request: prepare Welliddia for the Google Play closed test and the later production review (privacy policy, Data safety
form, account deletion). Builds on ADR 0052-0054 (web app, sessions, legal drafts), ADR 0061 (Turso store) and ADR 0098 (TWA).

## Findings that triggered the change (audit 2026-12-01)
- The policy said guest sign-in collects nothing; in fact every guest gets a row in `users` (random id, provider, created/last
  sign-in time) and guest favourites are stored server-side.
- It said "favourite teams **and matches**"; only teams are stored (`favorites(uid, team_id, added_at)`).
- `created_at`, `last_seen` (written at sign-in only), the provider and the plan were not disclosed; neither was the host's
  processing of IP address / user agent.
- The session cookie carried the display name and e-mail in a signed but readable payload.
- Guest data was never deleted: the cookie expires after 30 days, so the rows became unreachable but stayed forever.
- Both legal pages called themselves drafts; there was no public deletion page (Play requires one reachable without the app).

## Decision
1. **Cookie** (`src/web/session.py`): payload = provider, user id, expiry. Name and e-mail are read from the store when a page
   needs them (`routes.full`). Cookies issued before this ADR stay valid; a middleware re-issues them without the name/e-mail and
   with the SAME expiry (never extended). Flags unchanged and tested: HttpOnly, SameSite=Lax, Secure behind HTTPS, 30 days.
2. **Guest retention** (`UserStore.purge_expired_guests`): guest rows and guest favourites older than `GUEST_RETENTION_DAYS` = 35
   (30-day cookie + 5 days grace) are deleted. Safe by construction: a guest cookie is signed once at sign-in and never
   extended, so nothing older than 30 days can be reached by a live session. Signed-in users are never purged. The host has no
   scheduler, so the purge runs at most every 6 hours per process on a sign-in; a failure is logged (no personal data) and
   never blocks sign-in. Idempotent.
3. **Deletion**: public `/hesap-silme` (steps in app / on the web / by e-mail from the registered address, what is deleted, what
   may remain, 30-day answer time, guest accounts). `/hesabi-sil` now also refuses a foreign `Origin` (SameSite=Lax already
   keeps the cookie off cross-site POSTs) and still deletes only the caller's own id.
4. **Legal texts** (`src/web/pages.py`, English in `src/web/i18n.py`): final form (no draft notice, last-updated date), every
   statement checked against the code. Stated only what was verified: the site's server region (`x-vercel-id: fra1::iad1`
   observed live = Washington, D.C.), providers outside Türkiye. NOT stated (could not be verified from here): the Turso
   database region, Vercel's log retention period. No legal-compliance claim is made; a lawyer's review is still advised.

## Not changed
Forecasts, models, API, the Android app mode (ADR 0098 amendment), what is collected. No new AAB is needed: the app loads the
site, and these changes ship with the next site deploy.

## Policy risk recorded, not resolved here (owner decision)
The Android app hides the betting-style "Tavsiye(ler)" content with CSS (the HTML is still delivered); the website shows it
openly; the app still shows market-derived probabilities, the "Beraberlikte iade" market name, "Gamble Responsibly. 18+" and
`/hakkinda` text that mentions betting suggestions. See `docs/play_store/README.md` section 9.
