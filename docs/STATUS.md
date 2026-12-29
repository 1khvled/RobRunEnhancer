# Status

Updated 2026-12-29 for ROB RUN build `27672270` (v1.3.3). Latest work: crypto checkout + competition/live-demo site built and locally tested — **not deployed yet** (waiting for the real BEP20 wallet address); two HyperFrames marketing videos rendered + full marketing plan written ([docs/MARKETING.md](MARKETING.md)).

## Done

| Item | State | Evidence |
| --- | --- | --- |
| Driver mapping | Done on target machine | `\\.\RobRun`, `HKLM\SYSTEM\RobRun\RingToken`, live probes |
| Memory transport | Working | `rr_read`, batch reads, region queries via `rr_mem.c` |
| Build `27672270` offsets / class aliases | Done and live-verified | `src/overlay/robrun_offsets.h`, `robrun_sdk_offsets.h`, `rr_unity.c` `g_class_aliases`, [OFFSETS.md](OFFSETS.md) |
| Entry chain + BattleModel links | Done | `UnityEntry vtt -> Game ago +0xC8 -> GameModel agk +0x20 -> BattleModel zdd`, then entities `+0xC0`, camera `+0x360`, world `+0x528`, slots `+0x1B8` |
| Camera decoupled from local player | Done | `BattleCameraModel kjt`: `Orientation +0x20`, `Position +0x4C`, `DistanceToFollowTarget +0x70`; CinemachineBrain FOV `+0x90`, raw position `+0x100` |
| Fast class resolution | Done | `RR_CLS_OFF_CHAR 0x02cca7a0`, `RR_CLS_OFF_CAMERA 0x028a0910`, `RR_CLS_OFF_WORLD 0x02c69190` (validated in live region `0x176e0000000`) |
| World roster discovery | Working | `WorldEntitiesModel +0x18` dictionary; 3-pass scan; found new world after restart |
| ESP rendering | Verified live on `27672270` | `READ ... pid=10792 world=1796e955000 count=170 cam=1 fov=60.0`; `RENDER ... nrender=164..241 camvalid=1 focused=1` |
| Battle scene resolution | Verified live | `WD ... gworld=1796e955000 gcam=178f79cfd00 views=1796f593c40 aim=178e934e690` |
| Aim assist | Verified live on `27672270` | `AIM pick id=70384 ... dx=91.9 -> 66.8 -> 46.0`, steps `64,-16` / `64,-18` / `45,-29`, `locked=1` |
| Overlay profile cleaned | Done | Players-only profile (boxes/names/distance); `READ ... count=12` all `PLAYER`, `RENDER ... nrender=12 camvalid=1` |
| LOS tri-state + fallback | Done in source, compiled | `aa_clear_path()` rejects only `RR_LOS_BLOCKED`; geometry-only pick retry |
| Aim assist fully automatic + stronger tracking | Built (2026-12-26 14:49); live match check pending | New `aa_auto` (default 1): `aa_on=1` alone aims whenever the game window is focused, no key hold. Snapshot gate 8 ms, response `2 + 2*smooth` ms (4..22 ms; 6 ms at `smooth=2`), deadzone 0.25 px, per-step clamp `max(24, 180*cal)`. `RENDER ... aa_on=1 aa_auto=1 held=0 armed=1` confirmed live; `AIM t=... pick id=105901 ... dx=-0.0 dy=-0.0` confirmed auto-aim steering without any key held. Stale-lock fix: when the locked target disappears in auto mode the lock is dropped and the pick retried (previously stuck at `nopick ... locked=<old>`) |
| Roulette mini-game analysis | Done (static) | Outcome is server-authoritative: bet buttons build network commands (`icf`/`ifg : mew : met`) sent via `pfg.djop/djoh` (`pfy`) to `meu`; table/wheel state is the replicated composite provider `brq : jja` wrapped by `ybd`, and `nbf.xkzw` -> `nbc.domz` animates the wheel deterministically from replicated `ytor`/`ytol`/`ytoz`. Zero RNG call sites in any roulette class |
| CPU idle guard when game closed | Done in source, compiled | `scan_worker` idles when `g_rr_pid == 0`; attach attempts throttled |
| Diagnostics | Done | `ROBRUN_DIAG=1` -> `%APPDATA%\RobRun\overlay-diag.log`; no I/O otherwise |
| Elevated helpers | Done | `tools\rebuild-restart.ps1` (build + relaunch with diagnostics), `tools\launch-overlay.ps1` (relaunch only) |
| Private GitHub repository | Pushed | `https://github.com/1khvled/RobRunEnhancer` |
| v1.2.0 installer / launcher | Done (offline verified) | `Install.cmd` (per-user install + shortcuts + uninstall entry), `RobRunEnhancer.cmd` (self-elevate, auto-map, Steam launch, overlay), `Uninstall.cmd`; manual `map-driver.cmd` / `run.cmd` kept as fallbacks |
| v1.2.0 menu polish | Built | `ui_scale` 80–120, Save INI / Reload / Reset defaults, profile path display, theme sync fixes, colour slots 1/2 default `0x56A8FF`; live in-game render check pending (game closed) |
| v1.2.0 hardening (best effort) | Done | `menu.dat` XOR-packed from `menu.html` (key split between `build.ps1` and `menu_webview.cpp`); icon embedded; binary scan shows no plaintext HTML, source paths or PDB refs |
| v1.2.0 release package | Built | `dist/` (11 files) and `release/RobRunEnhancer-v1.2.0.zip`; elevated `--version` -> `RobRun 1.2.0.0` exit 0, `--driver-check` -> `RobRun driver: ready` exit 0 |
| Sales site + gated API | Live on Vercel (pre-crypto build `dpl_2FzV12gJi7QLH7SWvwgJjJhja2Cs`); crypto + competition rebuild is local/uncommitted | `site/` + `server/api/`: crypto checkout (`/api/checkout`, `/api/license` with on-chain USDT/USDC/BNB/BTC verification, stateless `RRO1.` order tokens), offline `RR1.` ECDSA P-256 licence signing, gated `/api/download` (signed licence or friend code), `/api/status`; competition page + live browser menu demo; no public zip or `install.ps1` (old paths 404); see `site/README.md` and `docs/COMPETITION.md` |

## Live state (last verified 2026-12-26 12:46; game and overlay stopped)

- Auto-aim verified live without any key held: `RENDER ... aa_on=1 aa_auto=1 aa_key=0x12 held=0 armed=1 ... focused=1 menu=0`, followed by `AIM t=122459514 pick id=105901 addr=209420d1540 dist=256 dx=-4.1 dy=-1.8 ... step=-5,-2` and `AIM ... dx=-0.0 dy=-0.0 ... step=0,0`.
- Found and fixed a stale-lock hang: after the locked target disappeared, auto mode stayed at `AIM ... nopick ... locked=<old addr>` because `held` never dropped. Rebuilt clean (14:49) with lock-drop + retry; not yet re-tested in a match.
- Overlay config in `%APPDATA%\RobRun\RobRun.ini`: players-only display (boxes/names/distance; `show_skeleton=0`, `cham_on=0`, loot/containers/doors/vehicles/radar/armor/weapon/head off); aim assist `aa_on=1`, `aa_auto=1`, `aa_key=18`, `aa_smooth=1`, `aa_fov_px=300`, `aa_aim_cal=100`, `aa_bone=0`, `aa_los_on=1`, `aa_target_clan=1`, `aa_target_police=1`.
- Game and overlay are currently stopped; no background helper processes remain.

## Known caveats

- `entry_roots()` legacy path via `RR_UNITY_GOM_RVA 0x2230768` still fails on long-lived processes (`stage=gom`); discovery relies on fast class slots, scene search and the validated full sweep. This is by design.
- The `27672270` update changed 7 mapped classes and all runtime class names; do not reuse `27650318` aliases or offsets (see [OFFSETS.md](OFFSETS.md)).
- `BattleModel+0x180` is NOT `BattleEntitiesModel` on this build (unrelated `oev`); use `+0xC0`.
- Generic aliases must include backtick arity (`ga`1`, `jmg`1`, `jjk`2`, ...); `mem`/`myy`/`mye<T>` are serializers, not `BoolData`/`IntData`.
- `tools/rebuild-restart.ps1` and `tools/launch-overlay.ps1` contain the absolute project path `C:\Users\Abdelli\Projects\RobRunEnhancer`; edit `$root` after cloning elsewhere.
- Mapping the driver required HVCI off, vulnerable-driver blocklist off and Defender exclusions on the test machine; restore them when not testing.
- `dump_27672270/` (hundreds of MB), `dump_new/`, `tools/*.pkl`, `tools/*.exe`, `recon/*.bin`, build outputs and `vendor/robrun-external-reader/` are git-ignored on purpose.

## Next

- Next live session: open the v1.2.0 menu in-game to confirm the rewritten `menu.html` renders, scales and saves/resets correctly in WebView2; confirm the stale-lock fix — locked target dies/disappears, then `AIM ... pick id=<new target>` follows instead of staying on `nopick`.
- Roulette: no further client-side work is possible; see the roulette section in [ENGINEERING_LOG.md](ENGINEERING_LOG.md) and `docs/roulette-analysis.md` for the evidence trail.

## v1.3.0 additions (2026-12-26, offline verified)

| Item | State | Evidence |
| --- | --- | --- |
| Hard lock (instant snap) | Built + offline verified | `aa_hard_lock=1` (default) in `menu_bridge.h` `BR_VERSION 21u`; `rr_aim_pick` pins the locked player even outside the FOV circle, single-step snap via `rr_aim_step(..., hard_lock=1, gain=1, limit=1000*calib)`; 7/7 PICK tests pass |
| Rate-normalised 3D velocity prediction | Built + offline verified | `rr_aim_predict` tracks vx/vy/vz with reversal-aware dt-normalised alpha (0.85 / 0.50 at 60 Hz), `frame_ms` EMA, lead `age_ms + frame*(1-g)/g`; closed-loop sim `sm=2 pred=1` rms 0.43–0.85 px vs 0.82–1.52 px baseline across 30/60/120 Hz, zigzag/jump/jitter/const; sim `REF_RAD` fixed to `0.57735027/540` |
| Offline one-device license | Built + offline verified | `rr_license.c/.h`: Crockford Base32 Machine ID, `RR1.<payload>.<sig>` ECDSA P-256/SHA-256 via Windows CNG, obfuscated embedded public key, `%APPDATA%\RobRun\license.key` storage, anti-debug check; activate/tamper/wrong-PC/bad-format/badge persist tests pass |
| Per-friend signed unlock | Built + offline verified | `lic_is_friend_code` compares salted SHA-256, stores only machine-bound `RRF1.<machine>.<b64url HMAC>` (68 chars); lowercase/uppercase/spaces, persistence, tamper and wrong-code-while-active tests pass; no plaintext code in source or exe |
| Activation UI + CLI | Built | `menu.html` license gate + Settings → License & Device; `--version`, `--driver-check`, `--machine-code`, `--license-status` print and exit immediately |
| Security & antivirus honesty page | Written | `site/security.html` with SHA-256 placeholders filled from the v1.3.0 package, VirusTotal lookups, SmartScreen/Defender steps and explicit "what we never claim" |
| v1.3.0 release package | Built | `tools/package-release.ps1 -Version 1.3.0`: one top-level folder, stripped `license.key`, `VERSION.txt` with per-file SHA-256 and licensing quick-start, `.zip.sha256` sidecar |

**Verification note:** no live in-game match test was run for the v1.3.0 aim changes; all aim tuning was done with the offline closed-loop snapshot/tick harness in scratch (removed after verification). The Desktop `RobRun.exe` was refreshed to the v1.3.0 build.

## v1.3.1 additions (2026-12-28)

| Item | State | Evidence |
| --- | --- | --- |
| Aim steering rate + stale-frame fix | Built + live-observed | `aa_tick` steers at most once per presented game frame (`game_frame_stamp()` gate), refreshes the render camera before each evaluation, suppresses in-flight resends (32 ms), and lets stale snapshots survive 250 ms; live `AIM` lines show `stamp=1 flight=1` |
| Lock retention | Built + live-observed | `rr_aim_lock_present()` / `rr_aim_lock_dead()` in `rr_aim.c`; a locked target is held up to 500 ms when missing from the snapshot (`lockhold reason=missing`), released immediately when dead, and released after 2000 ms blocked (LOS/projection); `AIM ... lockhold reason=blocked age=20` observed live |
| Reader / snapshot speed | Built + live-measured | `ReadThread` ABOVE_NORMAL→HIGHEST, `RenderThread` ABOVE_NORMAL, copy snapshot only on new `g_snapshot_seq`; `read_frame_clock` caches validated pointers; mixed-frame retry only when `pass_ms < 12.0`; live focused match: READ median 657/s (min 405, max 871), `snapavg` median 0.5 ms, `snapmax` worst 74.2 ms |
| Velocity predictor hardening | Built + offline verified | `dt==0` re-lead, `dt<4` keep velocity, `dt>120` reset, 250 ms age gate, 200 ms lead cap; offline `aimsim` (closed loop, steady ~2.6 px at 30 m / 5 m/s / 60 fps; juke 17.4 px recovering ~400 ms; lock_present/lock_dead/step/predict all pass) |
| v1.3.1 release package | Built | `tools/package-release.ps1 -Version 1.3.1` → `release/RobRunEnhancer-27672270-v1.3.1.zip` (836,950 bytes, SHA-256 `aa9b234ce4e1c6e401446b3d31a84aa2d0f792f13768ca5758c8a7392db0e066`); `VERSION.txt` lists 11 shipped files + itself; `RobRun.exe` 1,176,576 bytes SHA-256 `2a1f5ed6...` version 1.3.1.0 |
| Site + docs refreshed | Done | `site/` download URL, changelog v1.3.1 entry, FAQ item, security hashes/sizes updated; Vercel deploy staged with v1.3.1 zip |

**Live state (2026-12-28 02:21):** game closed by user; overlay stopped for the v1.3.1 rebuild. All aim/snapshot fixes are in the packaged v1.3.1 binary. Roulette remains server-authoritative (no client-side outcome control; see `docs/roulette-analysis.md`).

## v1.3.2 additions (2026-12-28)

| Item | State | Evidence |
| --- | --- | --- |
| Batched transform reads | Built + offline compiled | `rr_mem.c/.h` adds `rr_read_batch_ex(items, n, ok)` surfacing the driver's per-item reply flags while `rr_read_batch` keeps its old return contract; `snapshot_read` reads every non-hidden player's `tr+CTM` in batches of up to 64 items (per-item `rr_read` fallback only if the batch transport fails) and shares those samples between local-player selection and the roster loop |
| Batched rig prefetch | Built + offline compiled | `mesh_prefetch` gathers hierarchy headers (one batch) and the three rig arrays (one split batch; up to 20 closest candidates, 256-joint span, 5120-joint pool) for characters whose motion cache cannot be reused; `build_mesh_bones` takes the pooled slice via `mesh_prefetch_take` and keeps the direct-read fallback for anything not pooled |
| Lower render / repaint latency | Built + offline compiled | reader publishes then signals `g_snapshot_event`; `RenderThread` waits on the event (2 ms active / 48 ms idle) instead of `Sleep(1)`; `WM_APP+1` calls `UpdateWindow` for synchronous paint; `WM_PAINT` copies the newest published `g_buf[g_front]`/`g_cam[g_front]` under `g_cs` (fallback to `g_render` on transient invalid camera); `RENDER` diag adds `paints=`/`paintage=` |
| DirectWrite format cache | Built + offline compiled | `gpu.cpp` keeps up to 16 `IDWriteTextFormat` objects keyed by pixel size instead of recreating the format on every label; all released in `gpu_shutdown` |
| v1.3.2 release package | Built | `tools/package-release.ps1 -Version 1.3.2` → `release/RobRunEnhancer-27672270-v1.3.2.zip` (839,096 bytes, SHA-256 `90a74cb9e0dac4c97b8f8b9021c7dde7ace3bde9d440f4d9167ee22235965782`); `VERSION.txt` lists 11 shipped files + itself; `RobRun.exe` 1,180,160 bytes SHA-256 `ce6fe05c1b2fc2af86811c018a4582f53af4c2cc4671a0e523615da6cd5eb238`, version 1.3.2.0 |
| Site + docs refreshed | Done | `site/` download URL, changelog v1.3.2 entry, FAQ item, security hashes/sizes updated; Vercel deploy staged with v1.3.2 zip |

**Live state (2026-12-28):** game closed; overlay not running. v1.3.2 is built and packaged; live timing of the batched reader and paint path is pending the next game session. Roulette remains server-authoritative (no client-side outcome control; see `docs/roulette-analysis.md`).

## v1.3.3 additions (2026-12-29)

| Item | State | Evidence |
| --- | --- | --- |
| Enemy-only aim targeting | Built + offline tested | `rr_game.h` `rr_role_kind`/`rr_role_is_enemy`; `rr_aim.c` `aim_target_allowed` applied in both `rr_aim_pick` loops and `rr_aim_lock_present`: cop locks robbers, robber locks cops; citizens/hubbers/settlers/prisoners/unknown and same-team players skipped. 13/13 offline cases pass against the real `rr_aim.c` |
| Auto-aim toggle button + F2 hotkey | Built + offline compiled | `menu_bridge.h` `BR_VERSION 22u` adds `aa_toggle_key` (default `0x71` F2), `aa_enemy_only` (default 1), `aa_on` default 1, clan/police defaults 0; `rr_esp.c` hotkey id 4 with focus/menu gate + dynamic polled fallback; `rr_draw.c/.h` `rr_draw_aim_toggle_osd` badge; `menu.html` `#autoToggle` button, `#toggleBind` pill, enemy-only row; `menu_webview.cpp` 120 ms live state sync |
| Existing config migration | Built + offline compiled | `rr_config.c` `config_load_at` forces `aa_enemy_only=1`, `aa_target_clan=0`, `aa_target_police=0` when the loaded INI has no `aa_enemy_only` key |
| v1.3.3 release package | Built (rebuilt) | `tools/package-release.ps1 -Version 1.3.3 -SkipBuild` -> `release/RobRunEnhancer-27672270-v1.3.3.zip` (843,313 bytes, SHA-256 `570ce66084e24c65cb5dcf11224ded3fde912e0541ecca7d8a21489c2e063fe0`); `Install.cmd` now reads `Version:` from `VERSION.txt` for the HKCU Uninstall `DisplayVersion` (was hardcoded 1.3.0) and echoes that `%APPDATA%\RobRun` licence/settings are kept; bundled README updated for the checkout / success-page / friend-code flow. Binary hashes unchanged: `RobRun.exe` 1,188,352 bytes `3db3cbcfa92ad60b8c01637f0ba100e8e7d54d114ae20ddf4539624c9ec722c8` (1.3.3.0); `RobRun.sys` 9,728 `749b6b581cc81c240be2512080ec2d82c82f37fe616a94a5dfd5edd9eb073f03`; `RobRunMapper.exe` 458,240 `398f789a83aa55c973b52a7ef179c2050d6c98cddde01f486f603ee571c06ae4` |
| Site lockdown + Paddle API (superseded 2026-12-29 by crypto checkout — kept as history) | Live on Vercel (deploy `dpl_6jRFKokmuSfk2VFnDT8VawB3nGgF`, 2026-12-29) | No public downloads (every `/downloads/...`, `/install.ps1`, `/api/_common.js`, `/api/_release.js` route 404); `checkout.html` asks for Machine ID + confirmation; `POST /api/checkout` creates a Paddle draft transaction (inline $21 USD Full Access, `custom_data` product/plan/machine_id) or returns 503 `checkout_not_enabled` until Paddle onboarding finishes; Paddle.js overlay -> `success.html`; `POST /api/license` checks status paid/completed, custom data, Machine ID, customer email, USD grand total >= 2100, signs `RR1.` token; `POST /api/download` returns the embedded zip (843,313 bytes, SHA-256 verified) for a valid `RR1.` token or friend code; `friends.html` + `FRIEND_CODE_SHA256` (matches the code baked into `RobRun.exe`; plaintext not stored); `machine-id.ps1` helper; 5 sensitive env vars on Vercel production; `tools/deploy-site.ps1` stages/embeds/deploys and verifies live (pages 200, status metadata, blocked paths 404, wrong friend code 401, signed test licence download hash matches) |
| Old deployments + private repo | Done | All 9 earlier immutable Vercel deployment URLs redirect 302 to Vercel SSO (`vercel_authentication`), not the zip; `1khvled/RobRunEnhancer` is private; v1.3.3 GitHub Release carries zip + `.sha256` for invited collaborators |
| Site polish + unlisted friends page | Live on Vercel (deploy `dpl_2FzV12gJi7QLH7SWvwgJjJhja2Cs`, 2026-12-29) | `friends.html` is unlisted (`noindex,nofollow`) and linked from no public page (nav, hero, footer, FAQ, setup, security, success, terms, 404 all cleaned); `friends.html` itself still works at its direct URL. Header CTA is "Claim order" + "Buy — $21" on every page, mobile nav CTA "Get Full Access — $21", footer brand button, all pointing to `checkout.html?plan=full`. Hero redesigned (primary CTA "Get Full Access — $21", secondary "See what is inside", trust row, responsive h1 sizes; no horizontal overflow at 390 px). Body text >= 14 px (`.fine-print` 0.875 rem). Live checks: every public page 200 with 0 `friends.html` refs; `/api/status` release 843,313 B / `570ce660...`; checkout still 503 `checkout_not_enabled` (Paddle onboarding) |

## Crypto checkout + competition site (2026-12-29, built + tested locally — not deployed)

| Item | State | Evidence |
| --- | --- | --- |
| Crypto checkout backend | Written + locally tested | `server/api/_crypto.js` + `checkout.js` / `license.js` / `status.js` / `_common.js`. Coins: USDT + USDC (BEP20 tokens, 18 dec), BNB (native BSC, 18 dec), BTC (native, 8 dec). Rates: Coinbase spot → Binance → mempool.space. BSC via public JSON-RPC (`eth_getLogs` for tokens; 25-block scan + `cursor` paging for native BNB; 3 confirmations); BTC via mempool.space → blockstream.info (1 confirmation). Each order gets a unique random micro-tag amount and is signed as a stateless `RRO1.` token with `LICENSE_SIGNING_KEY_B64` (ECDSA P-256, same key as `RR1.` licences); 30-min quote + 60-min grace. No database, no new secrets, no payment processor. `POST /api/license` returns `waiting` / `pending` / `confirmed` / `expired`, and on confirmation signs the `RR1.` licence bound to the Machine ID + tx reference. |
| Paddle removed | Done | `PADDLE_API_KEY`, `PADDLE_CLIENT_TOKEN`, `PADDLE_ENVIRONMENT` deleted from Vercel production and `secrets/deploy.env`; remaining Vercel secrets: `LICENSE_SIGNING_KEY_B64`, `FRIEND_CODE_SHA256`. `tools/deploy-site.ps1` refuses to deploy if `site` pages/JS or `server/api/*.js` mention the retired processor, or if no valid BEP20 `0x` wallet is configured. |
| Wallet config | **Blocked on real address** | `server/api/_crypto.js`: `CRYPTO_BEP20_ADDRESS` override, default placeholder `REPLACE_WITH_BEP20_ADDRESS`; `CRYPTO_BTC_ADDRESS` override, default empty (BTC shown unavailable until set). Address validation: EVM `0x` + 40 hex non-zero; BTC bech32/base58. No deploy with placeholders. |
| Crypto site pages + JS | Written + browser-tested | `site/checkout.html` (Machine ID + confirmation, coin picker, pay panel with QR from vendored `assets/js/qrcode.js`, exact amount, address, token contract row for USDT/USDC, countdown, live status, order token in URL), `site/success.html` (order link/token claim + existing `RR1.` licence re-download), crypto copy across index/pricing/faq/security/setup/terms/refunds/privacy (effective 29 Dec 2026). |
| Competition study + pages | Done | `docs/COMPETITION.md` (8 providers: Calamari, Baam, GS23, GG Services, Nexus Ancient, Nexus Disconnect, Divine, elitepvpers median ≈$30/mo; sources, gaps, positioning). New `site/compare.html` ($21 vs $20–40/mo, cost-over-time table, head-to-head incl. rows we lose, survey table, 7-question FAQ + FAQPage JSON-LD). New `site/demo.html` + `site/menu-demo.html` (real v1.3.3 WebView2 menu with mocked bridge shim, `noindex`). Index `#demo` inline preview + `#value` stats; pricing `#market` value callout; 8-link desktop nav (Compare added) with collapse breakpoint raised to 1120 px; canonical footer Product column; `sitemap.xml` (13 URLs) + `robots.txt`; SEO titles/descriptions for ROB RUN cheat keywords; SoftwareApplication/Product/WebPage/FAQPage JSON-LD. |
| Real overlay renders | Done | 5 dashboard WebPs in `site/assets/img/` (1464×960: overlay-visuals, overlay-aim, overlay-world, overlay-colors, overlay-settings) + `og.png` (1200×630); index `#overlay` gallery, features `#menu` embed + `#dashboard` gallery. |
| Local verification | Passed | Backend: dummy env wallets, all coins create orders; real on-chain USDT / BNB / BTC matches verified; tampered, expired and grace-window cases pass. UI: local Node harness (real API handlers + stubbed rates/RPC, dummy wallets, signing key from `secrets/deploy.env`, never printed) + headless Chrome — **53/53 checks pass** (1440/390 layouts, zero console errors, zero horizontal overflow, nav sweep 1280→640 px, mobile nav at 1024 px opens 9 links, demo iframe 5 tabs + tab click, compare tables, pricing callout, checkout 4 coins + invalid Machine ID + USDT & BTC orders with QR/contract/`RRO1.` URL + `/api/checkout` 200 & `/api/license` polling 200, success forms + invalid licence error). JSON-LD parse OK; no font-size under 12 px. |
| Not tested / pending | — | Real paid transaction on production (needs real wallet + deploy); live deploy of this build; in-game overlay captures (existing `recon/*.png` unusable); git commit/push (all changes uncommitted on `master` at `4883da8`). |

**Next:** supply a real BEP20 `0x…` deposit wallet (and a BTC address if BTC should stay offered) → place it in `server/api/_crypto.js` and/or `secrets/deploy.env` + Vercel env → run `tools/deploy-site.ps1` (add `-SyncEnv` when using env overrides) → verify live `/api/status`, `/api/checkout`, `compare.html`, `demo.html`, `sitemap.xml` → commit + push `master`.

**Live state (2026-12-29):** game closed; overlay not running. The live site (latest deploy `dpl_2FzV12gJi7QLH7SWvwgJjJhja2Cs`, pre-crypto build) still serves the old Paddle-era checkout, which returns 503 `checkout_not_enabled`; the local working tree replaces it with the crypto checkout + competition/live-demo pages, verified locally but **not deployed** until the real BEP20 wallet address is supplied. v1.3.3 rebuilt package is deployed to https://robrun-enhancer.vercel.app (latest deploy `dpl_2FzV12gJi7QLH7SWvwgJjJhja2Cs` — friends page unlisted, hero/CTA polish) and live-verified (status reports 843,313 bytes / `570ce660...`; gated download via signed test licence matches SHA-256; wrong friend code 401; old public paths 404). Paid checkout returns 503 `checkout_not_enabled` until the Paddle account onboarding/KYC + website approval is completed — the rest of the buyer flow is ready. No in-game match test has been run for the enemy-role filter or toggle hotkey. Roulette remains server-authoritative (no client-side outcome control; see `docs/roulette-analysis.md`).


## Marketing assets (2026-12-29, rendered locally — not uploaded)

- `docs/MARKETING.md` — market snapshot (ROB RUN: 226,009 current players; 73,972 reviews/30 d at 47% positive; official Discord 881,503 members / 271,512 online; YouTube cheat uploads within hours; funnel sites wolfcheats.cc / atlascheats.wtf), ranked channels, funnel, pricing/promo budget, 10 content hooks, cold-outreach templates, 7/30-day calendars, KPIs, compliance.
- `marketing/videos/short-21-once/` — 1080×1920, 30 s, 7 scenes ("The receipt": $21 once vs $30/mo → $360/yr) + STORYLINES / SPEC / REVIEW; `check` **ok, 0 errors, 0 warnings** (22 contrast elements).
- `marketing/videos/promo-landscape/` — 1920×1080, 30 s re-composition + docs; `check` **ok, 0 errors, 0 warnings** (24 contrast elements).
- Renders: `marketing/renders/robrun-enhancer-short-1080x1920.mp4` (6.58 MB; −13.3 LUFS, −1.4 dBTP, 0 clipping) and `robrun-enhancer-promo-1920x1080.mp4` (7.83 MB; same audio) + posters and contact strips.
- Uses real overlay menu renders only — **no gameplay footage**; no voiceover; music "Drift Phonk Beat By JH" by Johnnie_Holiday (CC BY 4.0, credit mandatory).
- **Not done:** videos not uploaded, no outreach sent, audio not auditioned by ear, no affiliate/coupon or analytics tracking. Site deploy still blocked on the real BEP20 (and optional BTC) wallet address — deploy before publishing any video.
