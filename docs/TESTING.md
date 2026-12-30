# Testing

> **Build `27754565` status:** offsets and all 88 runtime class aliases were re-derived **statically** from the offline IL2CPP dump; the game was not launched. The first live session should confirm discovery, camera, ESP, aim target picks and the Raw Input hold-key fix, then mark `27754565` live-verified. Until then the only live-validated build is `27672270` (2026-12-26).

## 1. Offline checks (no game required)

### Single-file compile checks

```powershell
cd C:\Users\Abdelli\Projects\RobRunEnhancer
cmd /c tools\_chk_game.bat   # rr_game.c -> obj only
cmd /c tools\_chk_esp.bat    # rr_esp.c  -> obj only
cmd /c tools\_chk_aim.bat    # rr_aim.c  -> obj only
```

Expected: exit code 0. Only pre-existing `C4702` unreachable-code warnings in `rr_game.c` are tolerated.

### Full overlay build

```powershell
cd vendor\RobRunExternal
.\build.cmd -Target Overlay
```

Fails with `LNK1104` only while a running overlay holds `build\overlay\RobRun.exe`.

### Link a fresh binary without stopping the overlay

```powershell
cd C:\Users\Abdelli\Projects\RobRunEnhancer
cmd /c tools\_link_test.bat
```

Compiles `rr_game.c` and `rr_esp.c` and links `build\overlay\RobRun_new.exe` using the existing objects.

### Probe world discovery offline (game running)

```powershell
tools\wscan.exe
```

Expected output includes `GOOD w=<addr> n=<entries> live=<chars>` and a line like `regions=4391 hits=1207 good=1 ms=7953`.

## 2. Live validation runbook

### Prerequisites

- ROB RUN is open and at the main menu or in a match.
- Driver mapped this boot (`\\.\RobRun` exists, `RingToken` present). If not, run `tools\map-driver-elevated.ps1` elevated.
- No old overlay process left running (the restart script stops any `RobRun.exe`).

### Steps

1. **Restart overlay elevated with diagnostics**

   ```powershell
   Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\Users\Abdelli\Projects\RobRunEnhancer\tools\rebuild-restart.ps1'
   ```

   Check `tools\rebuild-restart.log`: `ELEVATED ok`, overlay PID started, expected exe size / timestamp.

2. **Confirm discovery in the diagnostic log**

   ```powershell
   Get-Content "$env:APPDATA\RobRun\overlay-diag.log" -Tail 40
   ```

   Look for:

   - `HINT loaded world=... pid=... live=N` **or** `WS done ... found=[nonzero]`;
   - `READ ... pid=<game pid> world=<addr> disc=... count>0 cam=1 fov=60.0`;
   - `RENDER ... nrender>0 camvalid=1 ... focused=1` while the game is focused;
   - `WD ... battle=1 views=1 aim=1` (once a match has resolved the battle scene).
   - `27754565` note: the old `RR_CLS_OFF_*` fast-class slots are rejected by `class_named()`, so discovery should fall back to the object-graph/scan resolvers; `INIT`/`WD` may take longer than on `27672270`. Do not present `27754565` as live-verified until these lines appear.

3. **Verify ESP visually**

   - Players should show boxes / skeletons / names / distances according to `%APPDATA%\RobRun\RobRun.ini`.
   - Toggle rendering with `Insert`, toggle the menu with `F1` (or `Ctrl+F1`).
   - Screenshots can be compared with `recon/live_esp*.png`.

4. **Verify aim assist**

   - With `aa_auto=1` (default) no key is held: aim assist runs whenever ROB RUN is focused and a valid enemy is inside the FOV circle.
   - Press `F2` (or the toggle key bound in the Aim section) or click **AUTO-AIM ON/OFF** in the menu: `RENDER` should flip `aa_on=1`/`aa_on=0`, a brief `AUTO-AIM ON/OFF` badge appears on the overlay, and the menu button updates live while the menu is open. F2 must not toggle while another application is focused.
   - With `aa_enemy_only=1` (default), a cop should only lock robbers and a robber only cops; citizens, hubbers, clan friends and police coworkers must never be picked. `RENDER` shows `aa_enemy=1`. `AIM pick id=...` lines must never point at a non-combat role.
   - Check `%APPDATA%\RobRun\overlay-diag.log`: `AIM pick ... dx= dy= step mx,my`, `mx`/`my` non-zero while off target; `AIM nopick` while only citizens/teammates are nearby.
   - If movement overshoots / undershoots, tune `aa_aim_cal` (lower = weaker, higher = stronger) or `aa_smooth` (1 fastest .. 10 smoothest).
   - Legacy `aa_auto=0`: hold `aa_key` (Alt by default) instead; `RENDER` shows `held=1`/`armed=1`.
     - **Raw Input mouse-button test (v1.4.0):** set `aa_auto=0` and `aa_key=2` (right mouse button) in `%APPDATA%\RobRun\RobRun.ini`, restart the overlay, hold RMB in the game and check for `RENDER ... held=1 armed=1 raw=0x02` and `AIM pick` lines. Release RMB and confirm `held=0 raw=0x00`. If `held` stays 0 while `raw=0x02` is present, the aim gate is the problem; if `raw=0x00` never changes, Raw Input registration or the `WM_INPUT` handler is the problem.
   - Offline filter check: build a tiny harness against `rr_aim.c` (see ENGINEERING_LOG section 19) and assert the role/relationship cases when changing target eligibility.

5. **Verify line of sight**

   - Check `losprobe` lines once battle is resolved: expect `CLEAR`, `BLOCKED` or `UNKNOWN`.
   - If every visible target reports `BLOCKED` and aim does not stick, set `aa_los_on=0` in `%APPDATA%\RobRun\RobRun.ini` and restart the overlay; the geometry code in `rr_los.c` / `rr_los_geom.c` can then be debugged separately.

6. **Verify idle behaviour**

   - Close ROB RUN.
   - Confirm overlay process CPU stays near zero:
     `Get-Process RobRun | Select-Object Id,CPU` twice a few seconds apart.
   - `overlay-diag.log` READ lines should show `pid=0 ... count=0`; no repeated `WS` sweeps.

## 3. Evidence locations

| What | Where |
| --- | --- |
| Overlay diagnostics (current) | `%APPDATA%\RobRun\overlay-diag.log` |
| World hint | `%APPDATA%\RobRun\world.hint` |
| User config | `%APPDATA%\RobRun\RobRun.ini` |
| Elevated restart transcript | `tools\rebuild-restart.log` |
| Mapper log | `tools\map-driver.log` |
| Screenshots / probe output / old live logs | `recon\` |
| Early session notes | `tools\STATE.md` |

## 4. Website / licensing verification (no game required)

The public site is private-mode: there are no public downloads. Payments are self-contained crypto (no processor, no card keys). Persistence is best-effort Supabase (`rr_orders`, `rr_licenses`, `rr_visits`, `rr_events`; DB failures are swallowed and the stateless `RRO1.` order token keeps working), with an unlisted admin console at `/admin.html`.

- **Deploy + live verification:** `powershell -ExecutionPolicy Bypass -File tools\deploy-site.ps1`. Pre-flight: refuses unless a valid BEP20 wallet is configured (`CRYPTO_BEP20_ADDRESS` or the default in `server/api/_crypto.js`) and refuses if any site page/JS or API function still references the retired card processor. Then it checks the release zip against its `.sha256` sidecar and `site/assets/js/config.js`, stages `site/` + `server/api/` in a temp folder (deleted in `finally`), embeds the zip into generated `api/_release.js`, deploys to Vercel production (`robrun-enhancer`, scope `obisidans-projects`), and verifies: pages 200 (incl. compare/demo); `/api/status` reports the expected release metadata, `checkout.configured: true` with USDT available, and `friends.configured: true`; an invalid order token returns 400; `/downloads/<zip>`, `.sha256`, `/install.ps1`, `/api/_common.js`, `/api/_release.js` return 404; a wrong friend code returns 401; a locally signed `RR1.` test licence downloads the zip with matching size and SHA-256. `-SyncEnv` pushes `LICENSE_SIGNING_KEY_B64`, `FRIEND_CODE_SHA256` and optional `CRYPTO_BEP20_ADDRESS` / `CRYPTO_BTC_ADDRESS` from gitignored `secrets\deploy.env` (values never printed).
- **Expected API behaviour (crypto):**
  - `POST /api/checkout` `{"plan":"full","machine_id":"XXXX-XXXX-XXXX-XXXX","coin":"usdt"}` → 200 `{ ok: true, order: { ..., amount: "21.xxxxxx", address: "0x…", token: "RRO1.…" } }`. Coins: `usdt`, `usdc`, `bnb` (BEP20) and `btc`; an unconfigured coin returns 503 `coin_unavailable`. Invalid machine ID / coin → 400; rate or chain outage → 503 `price_unavailable` / `chain_unavailable`.
  - `POST /api/license` `{"order":"RRO1.…"}` → 200 `{ ok: true, state: "waiting" | "pending" | "confirmed" | "expired", confirmations, required, order, txid?, tx_ref?, license?, release? }`. Tampered / invalid order token → 400 `invalid_order`. Confirmed orders sign `RR1.` for the Machine ID bound in the order; past the grace window → `state: "expired"`.
  - `POST /api/download` accepts `{"license":"RR1..."}` or `{"code":"<friend code>"}` and returns `application/zip`.
- **Local API harness (latest run 2026-12-29, commit `d4f978c`):** 113 API checks in the Node harness (0 failures) covering crypto orders/licences for all coins, tampered/expired/grace-window cases, Supabase order/licence persistence, the admin API (auth, overview, orders, licences, visits, events, manual licence generation, same-origin and rate-limit checks) and visit tracking; plus 68 headless-Chrome UI checks (1440/390 layouts, zero console errors, zero horizontal overflow, nav sweep, demo, compare, checkout, success, tracking beacon, admin console). The harness, Chrome profile and screenshots were deleted afterwards. A real end-to-end payment on production is still pending (needs the real wallet + deployment).
- **Earlier local API smoke harness (2026-12-29, pre-DB):** a throwaway Node script served `site/` + mounted `server/api/{status,checkout,license,download}.js`, loaded `LICENSE_SIGNING_KEY_B64` / `FRIEND_CODE_SHA256` from `secrets/deploy.env` (never printed), used dummy test wallets (`CRYPTO_BEP20_ADDRESS=0x1111…`, `CRYPTO_BTC_ADDRESS=bc1qw508d6…`) and stubbed price/RPC/BTC-API fetch calls so no external network was needed. Headless Chrome then ran 53 checks: layout + console cleanliness at 1440 px and 390 px, nav sweep 1280→640 px (inline 8-link nav fits above 1120 px, hamburger opens the full mobile nav below), live menu demo tab clicks, compare page tables, pricing callout, checkout coin render, invalid Machine ID error, USDT + BTC order creation (pay panel, token contract row, QR SVG, `RRO1.` URL, `/api/checkout` 200 + `/api/license` polling 200), success-page forms and invalid-license error. All passed; the harness, Chrome profile and screenshots were deleted afterwards. A real end-to-end payment on production is still pending (needs the real wallet + deployment).
- **Never live-test installer extraction on this PC** (`ROBRUN_SETUP_NO_LAUNCH=1` previously skipped the Defender exclusion and caused repeated quarantines/popups); verify the archive SHA-256 and read `Install.cmd`/`VERSION.txt` only.
- **Never print or commit** `secrets/` values, `LICENSE_SIGNING_KEY_B64`, `FRIEND_CODE_SHA256`, Vercel env values, private license keys or the plaintext friend code. `site/README.md` documents the environment variable names and staging layout.
