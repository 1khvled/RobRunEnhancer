# RobRun Enhancer — sales website

Dependency-free multi-page site plus a small serverless API, deployed together to Vercel (project `robrun-enhancer`, production `https://robrun-enhancer.vercel.app`).

- Static pages live in `site/` (plain HTML, CSS and JavaScript — no build step).
- API functions live in `server/api/` and are staged under `/api/` at deploy time. They run on Vercel's Node.js runtime.
- **The release archive is never a public file.** It is embedded (base64) into `api/_release.js` during deployment and served only by `POST /api/download` after a valid signed license or friend code is presented.

## Pages

| File | Purpose |
| --- | --- |
| `index.html` | Landing page: hero, highlights, features overview, how it works, pricing, FAQ, CTA |
| `features.html` | Deep dive on ESP, aim assist, triggerbot, loot intel, radar, menu and reliability |
| `pricing.html` | Single $21 one-time Full Access plan, included-features table, buying FAQ |
| `checkout.html` | Order summary, Machine ID entry + confirmation box, launches Paddle secure checkout |
| `success.html` | Post-payment claim page: verifies the Paddle transaction, signs the offline `RR1.` license, unlocks the download; also accepts an existing license key for re-download |
| `friends.html` | **Unlisted invite-only page** (`noindex,nofollow`, not linked from any public page): friend-code unlock verifies the code server-side, downloads the same release, and explains how to activate with the same code. Share the direct URL only with friends. |
| `setup.html` | Requirements, how to get the installer, install/launcher, activation, controls, recommended settings, troubleshooting |
| `security.html` | Why SmartScreen/AV may warn, published SHA-256 hashes, false-positive steps, offline license explained honestly |
| `changelog.html` | Release notes per game build |
| `faq.html` | Full FAQ (basics, buying, compatibility, safety, technical) |
| `terms.html`, `refunds.html`, `privacy.html` | Legal pages |
| `404.html` | Not-found page |
| `machine-id.ps1` | Read-only pre-purchase helper: prints the same Machine ID as `RobRun.exe --machine-code` |

There are no public download links and no `install.ps1`; the old `/downloads/...` and `/install.ps1` URLs return 404.

## How the flow works

1. **Checkout:** `checkout.html` asks for the buyer's Machine ID. `POST /api/checkout` (with `{ plan: "full", machine_id }`) creates a Paddle Billing transaction using an inline custom product/price: Full Access, `2100` USD cents, one-time, with `custom_data = { product: "robrun-enhancer", plan: "full", machine_id }`. The function returns the `txn_...` ID and the Paddle client token; the page opens Paddle.js overlay checkout (`Paddle.Checkout.open({ transactionId, settings: { displayMode: "overlay", successUrl } })`).
2. **License claim:** Paddle redirects to `success.html?txn=<id>` (the page also accepts Paddle's `_ptxn` parameter). The buyer enters the payment email and Machine ID again. `POST /api/license` fetches `GET /transactions/{id}?include=customer` from Paddle and checks: status is `paid`/`completed`, `custom_data.product/plan` match, the Machine ID equals the one bound at checkout, the customer email matches, and grand total is at least 2100 USD cents. It then signs `RR1.<payload>.<sig>` with the ECDSA P-256 key and returns the license.
3. **Gated download:** `POST /api/download` accepts either `{ license }` (verified offline from the token signature only, so re-downloads work without calling Paddle) or `{ code }` (friend code). On success it returns the bundled zip bytes with `Content-Disposition: attachment`.
4. **Friends (unlisted):** `friends.html` is reachable only at its direct URL, carries `noindex,nofollow` and is not linked from any other page or the public nav/footer. Friend codes are checked by comparing `SHA-256("RR-FRIEND-v1|" + lowercase(code without spaces))` against the `FRIEND_CODE_SHA256` env var with a constant-time compare. The plaintext code is never stored in the site, repo or environment. The same code is accepted by `RobRun.exe`'s activation screen (the hash is baked into the client).
5. **Status:** `GET /api/status` returns release metadata (version, build, filename, size, sha256) and booleans for whether checkout and friends are configured.

### API endpoints

| Endpoint | Method | Notes |
| --- | --- | --- |
| `/api/status` | GET / HEAD | Public metadata, no secrets |
| `/api/checkout` | POST | `{ plan, machine_id }` → `{ transactionId, checkoutUrl, clientToken, environment }`; returns `503 checkout_not_enabled` with a friendly message while Paddle onboarding is incomplete |
| `/api/license` | POST | `{ transaction_id, email, machine_id }` → `{ license, release, ... }` |
| `/api/download` | POST | `{ license }` or `{ code }` → `application/zip` attachment |

Shared helpers live in `server/api/_common.js`. Files starting with `_` inside `api/` are not deployed as functions by Vercel. `_release.js` is generated at deploy time and is gitignored.

## Environment variables (Vercel production)

Set in the Vercel project (stored as sensitive). The deploy script can sync them from `secrets/deploy.env` (gitignored) with `-SyncEnv`.

| Name | Value |
| --- | --- |
| `PADDLE_API_KEY` | Paddle Billing live API key (`pdl_live_...`) |
| `PADDLE_CLIENT_TOKEN` | Paddle.js client-side token (`live_...`) |
| `PADDLE_ENVIRONMENT` | `production` (or `sandbox` for a test store) |
| `LICENSE_SIGNING_KEY_B64` | PKCS#8 DER base64 of the ECDSA P-256 license signing key (`secrets/license-key.txt`); the code refuses to sign unless it matches the public key embedded in `RobRun.exe` |
| `FRIEND_CODE_SHA256` | 64-char hex SHA-256 of `"RR-FRIEND-v1|" + lowercased friend code` — the friend code already baked into `RobRun.exe` (value kept in `secrets/deploy.env` only) |

Never commit secrets or put them in `assets/js/config.js` (it is public).

## Configure `assets/js/config.js`

Public values only: release metadata (`version`, `gameBuild`, `zipName`, `sizeBytes`, `sha256`), plan name/price/tagline, optional Discord/support links. The deploy script refuses to deploy if the release metadata does not match `release/RobRunEnhancer-<build>-v<version>.zip`.

## Preview locally

Static pages can be served from `site/` with any static server, but `/api/*` calls only work on Vercel (or with `vercel dev` against a linked project). Opening `index.html` from disk is fine for layout checks; forms that call the API will report a network error.

## Deploying

```powershell
# normal deploy (env vars already on Vercel)
powershell -ExecutionPolicy Bypass -File tools\deploy-site.ps1

# also push the five env vars from secrets\deploy.env to Vercel production
powershell -ExecutionPolicy Bypass -File tools\deploy-site.ps1 -SyncEnv
```

The script:

1. Verifies the release zip against its `.sha256` sidecar and against `config.js`.
2. Stages `site/` + `server/api/*.js` under `api/` + generated `api/_release.js` + `vercel.json` in a temp folder under `%TEMP%\opencode` (deleted in `finally`).
3. Optionally syncs env vars, deploys with `vercel deploy --prod --yes --project robrun-enhancer --scope obisidans-projects`, then verifies:
   - pages 200; `/api/status` reports the correct release, checkout and friends configured, production environment;
   - `/downloads/...`, `/install.ps1`, `/api/_common.js`, `/api/_release.js` return 404;
   - `POST /api/download` rejects a wrong friend code (401) and serves the zip (hash-matched) for a freshly signed test license.

Latest verified production deploy: `dpl_2FzV12gJi7QLH7SWvwgJjJhja2Cs` (2026-12-29) — friends page hidden from public pages, hero/CTA/trust polish, all `deploy-site.ps1` live checks passed.

Older immutable deployment URLs (e.g. `robrun-enhancer-<hash>-obisidans-projects.vercel.app`) are protected by the project's Vercel Authentication / SSO setting and redirect unauthenticated visitors to `vercel.com/sso-api`; only the public production alias `https://robrun-enhancer.vercel.app` is publicly readable.

## Editing tips

- Shared header, footer and page titles are duplicated in each HTML file on purpose so the site works with JavaScript disabled. When changing navigation, update all pages.
- Styles live in `assets/css/style.css` with design tokens at the top (`:root`). Fonts are Russo One (headings) and Chakra Petch (body), loaded from Google Fonts.
- `assets/js/main.js` handles mobile navigation, scroll reveal, config-driven placeholders, Machine ID formatting, the Paddle.js checkout overlay, license claim, gated download and the friends flow.
- Text sizes follow a minimum 12 px metadata floor, 13 px chips/buttons and 14 px+ body/rows so the site stays readable on mobile.
- All HTML/JS files are UTF-8; edit them with a UTF-8 aware tool (PowerShell 5.1's `Get-Content` display can look garbled but the files are fine).
