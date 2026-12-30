# RobRun Enhancer — sales website

Dependency-free multi-page site plus a small serverless API, deployed together to Vercel (project `robrun-enhancer`, production `https://robrun-enhancer.vercel.app`).

- Static pages live in `site/` (plain HTML, CSS and JavaScript — no build step).
- API functions live in `server/api/` and are staged under `/api/` at deploy time. They run on Vercel's Node.js runtime.
- **The release archive is never a public file.** It is embedded (base64) into `api/_release.js` during deployment and served only by `POST /api/download` after a valid signed license or friend code is presented.
- **Payments are self-contained crypto only.** No payment processor, no card keys, no account system. The signed order token is the order and the blockchain is the source of truth; a Supabase database keeps best-effort order, licence, visit and event records for the admin console (`/admin.html`) — if the database is unreachable the stateless checkout and licence signing still work.

## Pages

| File | Purpose |
| --- | --- |
| `index.html` | Landing page: hero (3 CTAs), real overlay gallery (`#overlay`), inline live menu demo (`#demo`), highlights, $21-vs-market value block (`#value`), pricing, FAQ, CTA; SoftwareApplication + FAQPage JSON-LD |
| `features.html` | Deep dive on ESP, aim assist, triggerbot, loot intel, radar, menu and reliability; real Settings menu embed (`#menu`) + `#dashboard` gallery of the shipped overlay UI |
| `compare.html` | Competition study: $21 one-time vs the $20–40/month ROB RUN menu market, cost-over-time table, head-to-head feature table (including rows we lose), survey of 8 providers, 7-question FAQ + FAQPage JSON-LD (sources in `docs/COMPETITION.md`) |
| `demo.html` | Live interactive preview page: embeds `menu-demo.html` in a desktop frame, mobile note below 720 px |
| `menu-demo.html` | Copy of the shipped v1.3.3 WebView2 `menu.html` with a mocked WebView2 bridge shim (local state only) and a "Live preview" badge. `noindex`; excluded from the sitemap |
| `pricing.html` | Single $21 one-time Full Access plan, `#market` value callout, included-features table, buying FAQ, Product JSON-LD |
| `checkout.html` | Crypto checkout: Machine ID entry + confirmation, coin picker (USDT / USDC / BNB on BEP20, BTC), pay panel (QR, exact amount, address / token contract, countdown, live on-chain status), order link in the URL |
| `success.html` | "Track your order & license": open an order link or `RRO1.` token to resume/claim, or paste an existing `RR1.` license key to re-download |
| `friends.html` | **Unlisted invite-only page** (`noindex,nofollow`, not linked from any public page): friend-code unlock verifies the code server-side and downloads the same release. Share the direct URL only with friends. |
| `setup.html` | Requirements, how to get the installer, install/launcher, activation, controls, recommended settings, troubleshooting |
| `security.html` | Why SmartScreen/AV may warn, published SHA-256 hashes, false-positive steps, offline license explained honestly |
| `changelog.html` | Release notes per game build |
| `faq.html` | Full FAQ (basics, buying, compatibility, safety, technical) |
| `terms.html`, `refunds.html`, `privacy.html` | Legal pages (crypto-only payment wording, effective 30 Dec 2026) |
| `admin.html` + `assets/css/admin.css` + `assets/js/admin.js` | **Unlisted admin console** (`noindex,nofollow,noarchive`, no nav/sitemap links, `robots.txt` disallowed): password login → Overview / Orders / Licenses / Visitors / Events tabs. Not tracked, does not load `main.js`. |
| `404.html` | Not-found page |
| `machine-id.ps1` | Read-only pre-purchase helper: prints the same Machine ID as `RobRun.exe --machine-code` |
| `sitemap.xml`, `robots.txt` | 13 public URLs (excludes friends, menu-demo, success, 404, checkout, admin); robots points at the sitemap and disallows `/admin` |
| `assets/img/overlay-*.webp`, `assets/img/og.png` | Real overlay dashboard renders (1464×960 WebP) and 1200×630 Open Graph image |
| `assets/js/qrcode.js` | Vendored QR generator (no CDN) used for deposit-address QRs |

There are no public download links and no `install.ps1`; the old `/downloads/...` and `/install.ps1` URLs return 404.

## How the flow works

1. **Quote / order creation:** `checkout.html` asks for the buyer's Machine ID and coin. `POST /api/checkout` with `{ plan: "full", machine_id, coin }` (`usdt` | `usdc` | `bnb` | `btc`) fetches a USD rate (Coinbase spot → Binance → mempool.space fallback), adds a unique random micro-tag below one cent (so each order has an exact, identifiable amount), records the current block height (BSC) or tip height (BTC), and signs a stateless **`RRO1.`** order token with `LICENSE_SIGNING_KEY_B64` (ECDSA P-256 — the same key that signs licenses). Quote TTL is 30 minutes plus a 60-minute grace window. The token is self-contained; when the database is configured the server also records the order in `rr_orders` and an `order_created` event in `rr_events` (best-effort — DB failures never block checkout).
2. **Payment:** the page shows the exact amount, deposit address, network, token contract (for USDT/USDC), a QR of the address and a countdown, then polls `POST /api/license` with `{ order }` (plus paging cursors for large wallets). The order token is also written to the URL (`checkout.html?...&order=RRO1...`) so reloading or reopening resumes the same order; `success.html` accepts the full link or the token.
3. **On-chain verification (`POST /api/license`):** verifies the order token, checks expiry / grace, then reads public chain data:
   - **USDT / USDC (BEP20, 18 decimals):** `eth_getLogs` for `Transfer` events to the deposit wallet with the exact amount, on public BSC RPCs (`bsc-rpc.publicnode.com` → `bsc-dataseed.binance.org` → `1rpc.io/bnb`); 3 confirmations.
   - **BNB (native BSC):** scans recent blocks (25-block window with `cursor` paging) and matches a transaction to the wallet with the exact value; 3 confirmations.
   - **BTC (native, 8 decimals):** mempool.space address transactions with blockstream.info fallback; 1 confirmation.
   Returns `state`: `waiting` → `pending` (confirmations growing) → `confirmed`, or `expired`. When confirmed it signs `RR1.<payload>.<sig>` bound to the Machine ID (with the transaction reference) and returns `{ license, machine_id, release, order, txid, confirmations, ... }`. Status transitions, the issued licence and events (`order_pending`, `order_paid`, `license_issued`, `order_expired`) are persisted to `rr_orders` / `rr_licenses` / `rr_events` best-effort; an order always reuses its single stored licence row, and if the DB is down the licence is still signed statelessly.
4. **Gated download:** `POST /api/download` accepts `{ license }` (verified offline from the token signature, so re-downloads need no chain call) or `{ code }` (friend code) and returns the bundled zip with `Content-Disposition: attachment`. Successful downloads are recorded as `download_license` / `download_friend` events (best-effort).
5. **Friends (unlisted):** `friends.html` is reachable only at its direct URL, carries `noindex,nofollow` and is not linked from any other page or the public nav/footer. Friend codes are checked by comparing `SHA-256("RR-FRIEND-v1|" + lowercase(code without spaces))` against the `FRIEND_CODE_SHA256` env var with a constant-time compare. The plaintext code is never stored in the site, repo or environment. The same code is accepted by `RobRun.exe`'s activation screen (the hash is baked into the client).
6. **Status:** `GET /api/status` returns release metadata (version, build, filename, size, sha256), `checkout: { configured, price_usd, coins[] }` (each coin with `available`), `friends: { configured }`, `admin: { configured }` and `tracking: { configured }`.
7. **First-party visit counter:** every public page (not `/admin*`) loads `main.js`, which sends one `POST /api/track` beacon per page view (`navigator.sendBeacon` with a `fetch` fallback; `sessionStorage` `rr_sid` session id; path, referrer, UTM params, language). No cookies, no raw IP stored: `visitor_hash` = first 32 hex of HMAC-SHA256(`ADMIN_SESSION_SECRET`, `rr-visit-v1|<YYYY-MM-DD>|<ip>|<ua>`), so it rotates daily. Bot user agents and `/admin*` paths are skipped. Rows go to `rr_visits`.

### API endpoints

| Endpoint | Method | Notes |
| --- | --- | --- |
| `/api/status` | GET / HEAD | Public metadata, no secrets |
| `/api/checkout` | POST | `{ plan: "full", machine_id, coin }` → `{ ok, order }` (order includes `token`, `amount`, `address`, `contract`, `expires_at`, `confirmations_required`, ...). `400` invalid machine ID / coin; `503 coin_unavailable` or `chain_unavailable` |
| `/api/license` | POST | `{ order, cursor?, history?, tx? }` → `{ ok, state, order, confirmations, required, txid?, tx_ref?, license?, machine_id?, release? }` |
| `/api/download` | POST | `{ license }` or `{ code }` → `application/zip` attachment |
| `/api/track` | POST | `{ path, session, referrer?, lang?, utm? }` → `204` always (fire-and-forget). Bot UAs, `/admin*` paths and bad JSON are ignored/`400`; never reveals whether storage worked |
| `/api/admin` | GET / POST | Admin API — see below. Cookie session required for everything except `login`, `logout`, `me` |

Shared helpers live in `server/api/_common.js` (signing, token verify, release metadata), `server/api/_crypto.js` (coins, rates, chain checks, order token), `server/api/_db.js` (PostgREST fetch helper + order/licence/event writers), `server/api/_track.js` (request geo/UA/referrer/visitor-hash parsing) and `server/api/_admin.js` (admin password hash, cookie signing, rate limit). Files starting with `_` inside `api/` are not deployed as functions by Vercel. `_release.js` is generated at deploy time and is gitignored.

### Admin API (`/api/admin`)

Auth: `ADMIN_PASSWORD_HASH = sha256("RR-ADMIN-v1|" + password)` compared in constant time; session = HMAC-SHA256-signed `rr_admin` cookie (`HttpOnly; SameSite=Strict; Path=/; Max-Age=43200`, `Secure` when the request is https). Login is rate-limited to 8 failures per 10 minutes per visitor hash + IP, and every POST checks same-origin (`Origin`/`Referer`/`Sec-Fetch-Site`). The cookie is stateless (12 h TTL); logout clears it client-side.

| Action | Method | Body / query | Returns |
| --- | --- | --- | --- |
| `login` | POST | `{ password }` | `{ ok, expires_at }` + `Set-Cookie`; `401 invalid_password`, `429 rate_limited` |
| `logout` | POST | — | `{ ok }` + expired cookie |
| `me` | GET | — | `{ ok, configured, authenticated, expires_at? }` |
| `overview` | GET | `days` (0 = all time, default 30) | `{ ok, stats, meta }` — totals, daily series, top pages/referrers/countries, recent paid orders, event counts, release/checkout/db flags |
| `orders` | GET | `state`, `q` (order id / machine id / txid with or without `0x`), `limit`, `offset` | `{ ok, orders[], total, limit, offset }` (signed `token` omitted) |
| `licenses` | GET | `source` (`purchase`/`manual`), `q` (machine id / licence id / order id), `limit`, `offset` | `{ ok, licenses[], total, ... }` |
| `visitors` | GET | `days`, `path`, `country`, `device`, `browser`, `os`, `limit`, `offset` | `{ ok, visits[], total, ... }` (raw user agent not returned) |
| `events` | GET | `type`, `days`, `limit`, `offset` | `{ ok, events[], total, ... }` |
| `generate_license` | POST | `{ machine_id, note? }` | signs a new `RR1.` licence for that Machine ID and stores it with `source: "manual"`, `created_by: "admin"` → `{ ok, license }` |
| `order_note` | POST | `{ id, note }` | updates `rr_orders.note` (max 1000 chars) |
| `sync_order` | POST | `{ id }` | re-checks one stored order on-chain via `checkOrder`, persists the transition and issues/reuses the licence → `{ ok, result }` |
| `sync_orders` | POST | `{ limit? }` (max 25) | checks the most recent open (`waiting`/`pending`) orders and expires any past grace window → `{ ok, checked, expired, remaining, results[] }` |

### Coins, decimals and confirmations

| Coin | Chain / standard | Contract | Decimals | Confirmations |
| --- | --- | --- | --- | --- |
| USDT | BNB Smart Chain (BEP20 token) | `0x55d398326f99059fF775485246999027B3197955` | 18 | 3 |
| USDC | BNB Smart Chain (BEP20 token) | `0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d` | 18 | 3 |
| BNB | BNB Smart Chain (native) | — | 18 | 3 |
| BTC | Bitcoin (native) | — | 8 | 1 |

Deposit wallets (`server/api/_crypto.js`): `CRYPTO_BEP20_ADDRESS` (env override) or the in-file default, and `CRYPTO_BTC_ADDRESS` (env override, empty by default). The defaults are validated at request time (`0x` + 40 hex, not the zero address; BTC bech32 or base58) — while a wallet is a placeholder `REPLACE_WITH_BEP20_ADDRESS` / empty, that coin simply shows as unavailable and `/api/status` reports `checkout.configured: false`. **As of 2026-12-29 the real BEP20 wallet has not been supplied yet, so the crypto build has not been deployed** — the production site still serves the previous build.

## Environment variables (Vercel production)

Set in the Vercel project (stored as sensitive). The deploy script can sync them from `secrets/deploy.env` (gitignored) with `-SyncEnv` (required: `LICENSE_SIGNING_KEY_B64`, `FRIEND_CODE_SHA256`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `ADMIN_PASSWORD_HASH`, `ADMIN_SESSION_SECRET`; optional: `CRYPTO_BEP20_ADDRESS`, `CRYPTO_BTC_ADDRESS`). No payment-processor variables exist any more.

| Name | Required | Value |
| --- | --- | --- |
| `LICENSE_SIGNING_KEY_B64` | yes | PKCS#8 DER base64 of the ECDSA P-256 license signing key (`secrets/license-key.txt`); used to sign both licenses (`RR1.`) and order tokens (`RRO1.`); the code refuses to sign licenses unless it matches the public key embedded in `RobRun.exe` |
| `FRIEND_CODE_SHA256` | yes | 64-char hex SHA-256 of `"RR-FRIEND-v1|" + lowercased friend code` — the friend code already baked into `RobRun.exe` (value kept in `secrets/deploy.env` only) |
| `CRYPTO_BEP20_ADDRESS` | optional | Real BEP20 (BNB Smart Chain) deposit address `0x…`; overrides the constant in `server/api/_crypto.js` |
| `CRYPTO_BTC_ADDRESS` | optional | Bitcoin deposit address (bech32 `bc1…` or base58 `1…`/`3…`); when empty, BTC is shown as unavailable |
| `SUPABASE_URL` | for admin/DB | Supabase project URL (`https://fvuxrevpoildgfpzowpd.supabase.co`). When missing, DB features switch off gracefully (stateless checkout/licence keep working) |
| `SUPABASE_SERVICE_ROLE_KEY` | for admin/DB | Supabase `service_role` key — server-side only, bypasses RLS. Never expose to the browser |
| `ADMIN_PASSWORD_HASH` | for admin | `sha256("RR-ADMIN-v1|" + password)` (64 hex). The plaintext password is only in `secrets/admin-password.txt` (gitignored) |
| `ADMIN_SESSION_SECRET` | for admin + tracking | random secret used to HMAC-sign the `rr_admin` cookie and to derive the daily `visitor_hash` |

### Database (Supabase)

Project `fvuxrevpoildgfpzowpd` ("Finance tracker", eu-west-3) hosts four new `public.rr_*` tables plus one function, defined in `server/db/schema.sql` (existing tables are not touched):

| Object | Purpose |
| --- | --- |
| `rr_orders` | One row per checkout order: id, token, coin, amount, address, machine_id, state (`waiting`/`pending`/`confirmed`/`expired`), confirmations, txid, tx_ref, geo, referrer, ip_hash, license_id, note, timestamps. Partial unique index on `order_id` for licences |
| `rr_licenses` | Issued licences: machine_id, plan, license key, source (`purchase`/`manual`), order_id (unique when set), txid, tx_ref, note, created_by |
| `rr_visits` | One row per tracked page view (see visit counter above) |
| `rr_events` | Audit/event log: `order_created`, `order_pending`, `order_paid`, `order_expired`, `license_issued`, `license_manual`, `download_license`, `download_friend`, `admin_login`, `admin_login_failed` … |
| `rr_admin_stats(p_days integer)` | SQL function aggregating everything the Overview tab needs in one call |

RLS is enabled on all four tables with no `anon`/`authenticated` policies; table privileges are revoked from `anon`/`authenticated` and granted to `service_role` only, so the browser can never read them even with the public anon key.

Never commit secrets or put them in `assets/js/config.js` (it is public). Deposit wallet addresses are public and are the only values intended to live in source.

## Configure `assets/js/config.js`

Public values only: release metadata (`version`, `gameBuild`, `zipName`, `sizeBytes`, `sha256`), plan name/price/tagline, optional support links. The deploy script refuses to deploy if the release metadata does not match `release/RobRunEnhancer-<build>-v<version>.zip`.

## Preview locally

Static pages can be served from `site/` with any static server, but `/api/*` calls only work on Vercel (`vercel dev` against a linked project) or with a local Node harness that mounts `server/api/{status,checkout,license,download,track,admin}.js` and loads the env from `secrets/deploy.env` plus test wallets in `CRYPTO_BEP20_ADDRESS` / `CRYPTO_BTC_ADDRESS`. Opening `index.html` from disk is fine for layout checks; the checkout page will report that payment methods could not be loaded without the API. `menu-demo.html` and `demo.html` work fully offline.

## Deploying

```powershell
# normal deploy (env vars already on Vercel)
powershell -ExecutionPolicy Bypass -File tools\deploy-site.ps1

# also push LICENSE_SIGNING_KEY_B64, FRIEND_CODE_SHA256, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, ADMIN_PASSWORD_HASH, ADMIN_SESSION_SECRET and any CRYPTO_* values from secrets\deploy.env
powershell -ExecutionPolicy Bypass -File tools\deploy-site.ps1 -SyncEnv
```

The script:

0. Pre-flight: refuses to run unless a valid BEP20 address (`0x` + 40 hex) is present in `CRYPTO_BEP20_ADDRESS` or as the default in `server/api/_crypto.js`, and refuses if any file in `site/*.html`, `site/assets/js/{main,config}.js` or `server/api/*.js` still mentions the retired card processor.
1. Verifies the release zip against its `.sha256` sidecar and against `config.js`.
2. Stages `site/` + `server/api/*.js` under `api/` + generated `api/_release.js` + `vercel.json` in a temp folder under `%TEMP%\opencode` (deleted in `finally`).
3. Optionally syncs env vars (`-SyncEnv`), deploys with `vercel deploy --prod --yes --project robrun-enhancer --scope obisidans-projects`, then verifies:
   - pages 200 (`/`, features, pricing, compare, demo, checkout, friends, success, setup, security, faq, sitemap.xml, machine-id.ps1);
   - `/api/status` reports the correct release, a configured crypto checkout with USDT available, and friends configured;
   - `POST /api/license` rejects an invalid order token (400);
   - `/admin.html` returns 200 and `GET /api/admin?action=me` returns `authenticated: false`, `configured: true`;
   - `POST /api/admin?action=login` with a wrong password returns 401, and with the password from `secrets/admin-password.txt` returns 200 + cookie and `overview` returns 200;
   - `/downloads/...`, `/install.ps1`, `/api/_common.js`, `/api/_release.js`, `/api/_db.js`, `/api/_track.js`, `/api/_admin.js` return 404;
   - `POST /api/download` rejects a wrong friend code (401) and serves the zip (hash-matched) for a freshly signed test license;
   - `POST /api/track` returns 204.

Latest verified production deploy: `dpl_2FzV12gJi7QLH7SWvwgJjJhja2Cs` (2026-12-29) — the **pre-crypto** build (friends page unlisted, hero/CTA polish). The crypto checkout + competition/live-demo + admin/tracking/DB build passes local tests (113 API checks in the Node harness + 68 headless-Chrome UI checks) but has **not been deployed yet**: it waits for the real BEP20 wallet address (and optionally a BTC address). See `docs/STATUS.md`.

Older immutable deployment URLs (e.g. `robrun-enhancer-<hash>-obisidans-projects.vercel.app`) are protected by the project's Vercel Authentication / SSO setting and redirect unauthenticated visitors to `vercel.com/sso-api`; only the public production alias `https://robrun-enhancer.vercel.app` is publicly readable.

## Editing tips

- Shared header, footer and page titles are duplicated in each HTML file on purpose so the site works with JavaScript disabled. When changing navigation, update all pages (desktop nav `.nav-links` + mobile nav `.mobile-nav` are both generated per page; desktop nav has 8 links and collapses to the hamburger at `max-width: 1120px`).
- Styles live in `assets/css/style.css` with design tokens at the top (`:root`). Fonts are Russo One (headings) and Chakra Petch (body), loaded from Google Fonts. Note: `.callout` is an older docs-page style — new marketing callouts use `.value-callout` so they do not collide.
- `assets/js/main.js` handles mobile navigation, scroll reveal, config-driven placeholders, Machine ID formatting, the crypto checkout (coin picker, QR, polling, countdown), order claim and license re-download, and the friends flow.
- `menu-demo.html` is a copy of `vendor/RobRunExternal/resources/menu.html` with an injected `noindex` meta tag, a dark backdrop style and a `#rr-demo-shim` script (mocked `window.chrome.webview.postMessage` bridge) that must stay before the menu's main script. Regenerate it from the shipped menu rather than editing by hand.
- Text sizes follow a minimum 12 px metadata floor, 13 px chips/buttons and 14 px+ body/rows so the site stays readable on mobile.
- All HTML/JS files are UTF-8; edit them with a UTF-8 aware tool (PowerShell 5.1's `Get-Content` display can look garbled but the files are fine).
