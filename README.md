# RobRunEnhancer

**External ESP / wallhack + aim assist stack for ROB RUN** (Steam appid `4262460`, build `27754565`, EAC_EOS).

A kernel-assisted memory reader, a Win32 / D3D11 overlay with a WebView2 menu, and the complete reverse-engineering trail used to bring it back to life on the current game build.

> **Latest release:** **v1.4.0** (build `27754565`, static re-derivation) — Full Access is sold on the website through autonomous crypto checkout (one-time $21; enter a Machine ID, pay in USDT, USDC or BNB on BEP20 or in BTC, and the checkout page verifies the transfer on-chain, signs your offline license key and unlocks the installer): <https://robrun-enhancer.vercel.app/checkout.html?plan=full>. Friends download the same archive free with a friend code at <https://robrun-enhancer.vercel.app/friends.html>. The repository is private; the release archive is also attached to [GitHub Releases](https://github.com/1khvled/RobRunEnhancer/releases/latest) for invited collaborators. Enemy-role-only aim assist (cop vs robber, citizens and teammates skipped) with a one-click / F2 auto-aim toggle, hard lock and rate-normalised 3D velocity prediction, one-device offline ECDSA P-256 licensing (plus friend-code unlock), Security & antivirus honesty page with published SHA-256 hashes, and a [competition study + price comparison](https://robrun-enhancer.vercel.app/compare.html) plus a live browser preview of the real overlay menu. The sales website source lives in [`site/`](site/README.md) with its Vercel functions in [`server/api/`](server/api/).

> **Status:** **statically re-derived for build `27754565`** — v1.4.0 updates all 88 runtime class aliases and the moved `BattleModel`, `BattleEntitiesModel`, `BattleEntitiesUpdater`, `BattleAimTargetUpdater`, `BattleCameraModel` and voice-chat offsets from the offline IL2CPP dump, and adds a Raw Input hold-key aim fix. **Nothing on build `27754565` has been live-verified yet** (the game was not launched); the last live validation was build `27672270` on 2026-12-26 (ESP, camera, aim target picks). The hold-key fix awaits an in-game test. The old build `27672270` live evidence is kept below as history.

---

## Install in 60 seconds (no build, no developer tools)

**This repository is source only — compiled binaries are not committed. Do not build from source to install it.**

**There is no public download and no one-line installer.** The v1.4.0 archive is served only through the website's gated API, after a paid order or a valid friend code (the old `/downloads/...` and `/install.ps1` URLs return 404):

- **Paid — Full Access, $21 one-time:** open <https://robrun-enhancer.vercel.app/checkout.html?plan=full>, enter the Machine ID of the PC you will play on (run the read-only helper <https://robrun-enhancer.vercel.app/machine-id.ps1> if needed), pick a coin (USDT, USDC or BNB on BEP20, or BTC) and send the exact shown amount to the wallet on screen. The page watches the blockchain live: once the transfer confirms, it signs your offline `RR1.` license key for that Machine ID and unlocks the download. The order link (or the [success page](https://robrun-enhancer.vercel.app/success.html)) is your receipt — open it again any time to see payment status, get the license key and re-download. No card, no account, no payment processor. Before paying for the first time, try the [live menu demo](https://robrun-enhancer.vercel.app/demo.html) and read the [price comparison](https://robrun-enhancer.vercel.app/compare.html).
- **Friends — free:** enter your friend code at <https://robrun-enhancer.vercel.app/friends.html> to download the same archive for free. The same code unlocks the overlay in the activation screen.
- **Invited collaborators:** the archive and `.sha256` are attached to the private repo's GitHub Release.

The release archive is `RobRunEnhancer-27754565-v1.4.0.zip` (**843,955 bytes**). SHA-256:

```text
3b5e83612d4404c9b5064d7d3fcc0b9f77c75a1d4c5dd7cdcf95c070184759b0
```

1. Download the zip from the success page (paid) or the friends page (friend code) and verify the hash: `Get-FileHash .\RobRunEnhancer-27754565-v1.4.0.zip -Algorithm SHA256` must print the value above. A `.sha256` sidecar is attached to the GitHub Release.
2. Extract the zip into its own folder.
3. Double-click `Install.cmd` (per-user install + Desktop/Start Menu shortcuts + Windows uninstall entry; upgrades keep your license and settings in `%APPDATA%\RobRun`, refresh the shortcuts, and the Uninstall entry reads its version from `VERSION.txt`) or `RobRunEnhancer.cmd` (portable). Approve the administrator prompt once.
4. Start ROB RUN through Steam if it is not already running; the launcher maps the driver and opens the overlay. Press `F1` in a lobby for the menu. On first launch, paste your `RR1.` license key (or friend code) into the activation screen and press **Activate** — activation is fully offline.

**Windows requirements:** Windows 10/11 x64, ROB RUN installed through Steam, WebView2 Runtime (preinstalled on Windows 11). Nothing else — no Visual Studio, no WDK.

**SmartScreen / antivirus:** the binaries are unsigned, so Windows may show "Windows protected your PC" (More info → Run anyway **only if the SHA-256 matches**). Defender may quarantine `RobRun.exe` or `RobRunMapper.exe` as a known heuristic false positive — see [site/security.html](site/security.html) for what each alert means and how to restore/report it. Never disable real-time protection system-wide.

**Using an AI agent (DeepSeek, Claude Code, Codex, OpenCode, …)?** Point it at [`AGENTS.md`](AGENTS.md): install only through the private site flow (paid licence or friend code), verify the archive hash, run `Install.cmd` — do not build and do not use the old public `/downloads/...` or `/install.ps1` URLs (they return 404).

---

## Table of contents

- [Highlights](#highlights)
- [Status at a glance](#status-at-a-glance)
- [Architecture](#architecture)
- [Repository layout](#repository-layout)
- [Build and run](#build-and-run)
- [Configuration](#configuration)
- [Diagnostics](#diagnostics)
- [Reverse-engineering highlights](#reverse-engineering-highlights)
- [Verification and evidence](#verification-and-evidence)
- [Live validation (build `27672270`, historical)](#live-on-build-27672270-2026-12-26-pid-10792)
- [Risks and scope](#risks-and-scope)
- [Documentation](#documentation)
- [Credits](#credits)

---

## Highlights

- **Kernel memory transport** - `RobRun.sys` mapped with a kdmapper-based loader, request/response ABI with batched reads, region queries and process base discovery.
- **Runtime-resolved IL2CPP classes** - obfuscated runtime class names (`swn`, `yer`, `yea`, `pen`, `pct`, `ped`, `hfy`, `hxq`, `aoy`, `rlw`, ...) are mapped to clean semantic names in one alias table; fast class resolution uses cached class-object slots instead of rescanning the heap.
- **Full ESP suite** - player boxes, skeletons, head markers, names, weapons, distance, armour, health, crouch and hidden-in-object state; loot, containers, doors, dropped / vehicle loot with rarity filters; vehicle markers, chams and occupants; skinned chams; local radar.
- **Aim assist** - ten selectable joint groups, pixel FOV, fully automatic mode (`aa_auto`, no key hold) or hold-key activation, **hard lock (instant snap, `aa_hard_lock=1` by default)** that holds the locked target outside the FOV circle until it dies or becomes invalid, rate-normalised 3D velocity prediction (`aa_predict`) with reversal-aware alpha and snapshot-age + easing-lag lead, smoothing / calibration for soft-assist mode, range limit, enemy-role targeting by default (citizens, hubbers and same-team players skipped; clan / police switches are opt-in), a tri-state line-of-sight filter with automatic geometry-only fallback, and an AUTO-AIM ON/OFF button plus rebindable toggle hotkey (F2 by default).
- **Roulette analysis** - static pass shows the roulette mini-game is server-authoritative: bets are network commands, table/wheel state is replicated data, and no roulette class uses RNG ([docs/roulette-analysis.md](docs/roulette-analysis.md)).
- **Resilient world discovery** - three-pass memory sweep (recent character regions -> private writable heap -> all committed readable regions), persisted validated world hint, adaptive retry cadence and a hard CPU idle guard when the game is not running.
- **WebView2 menu** - Liquid-style acrylic panel, live search, five themed pages (Visuals / Aim / World / Colours / Settings), accent / background / opacity / UI scale controls, named theme presets, 15 colour slots, profile Save INI / Reload / Reset defaults, persisted settings in `%APPDATA%\RobRun\RobRun.ini`.
- **One-click install & launch** - `Install.cmd` installs per-user with Desktop and Start Menu shortcuts plus an HKCU uninstall entry; `RobRunEnhancer.cmd` elevates once, maps the driver automatically, opens ROB RUN through Steam if needed and starts the overlay. `Uninstall.cmd` removes everything (optionally saved settings). Manual `map-driver.cmd` / `run.cmd` remain as fallbacks.
- **Release hardening (best effort)** - embedded menu markup is XOR-obfuscated into a generated `menu.dat` resource, release binaries ship no PDB paths, source names or plaintext UI markup, and the app icon/version resource are embedded. Not a guarantee against a determined reverse engineer.
- **Offline one-device licensing** - `rr_license.c` derives a stable 16-character Machine ID from MachineGuid + SMBIOS UUID + volume serial, verifies `RR1.<payload>.<sig>` ECDSA P-256 tokens with Windows CNG against an obfuscated embedded public key, persists to `%APPDATA%\RobRun\license.key`, and gates ESP / aim / triggerbot until active. Friend codes are verified offline against an obfuscated constant hash and save only a machine-bound `RRF1.` token; no activation server, no plaintext friend code in the binary.
- **Sales website + gated API** - dependency-free static site in `site/` with Vercel Node functions in `server/api/`: autonomous crypto checkout for a single one-time $21 Full Access licence (USDT, USDC, BNB on BEP20 or BTC — on-chain payment verification with unique per-order amounts, no payment processor, no accounts; a Supabase database stores orders and licences best-effort with a stateless fallback, plus an unlisted admin console and opt-in first-party visit tracking), signed offline `RR1.` licence issuance once the transfer confirms, order-link re-download, friend-code gated free download, and no public archive/installer URL. The site also ships real overlay screenshots, a live in-browser demo of the actual WebView2 menu (`demo.html`), and a sourced competition/price comparison page (`compare.html`, see [`docs/COMPETITION.md`](docs/COMPETITION.md)). Deploy with `tools/deploy-site.ps1` (embeds the release zip server-side; refuses to deploy until a real BEP20 wallet address is configured); see [`site/README.md`](site/README.md).
- **Opt-in diagnostics** - zero I/O in normal operation; set `ROBRUN_DIAG=1` to stream structured READ / RENDER / AIM / scan / battle-log lines to `%APPDATA%\RobRun\overlay-diag.log`.

---

## Status at a glance

| Area | State | Notes |
| --- | --- | --- |
| Driver + mapper | Working on target machine | Mapped via kdmapper; `\\.\RobRun` created, `RingToken` stored, `rr_read` verified live |
| Offsets / aliases (build `27754565`) | Static re-derived, **not live-verified** | All 88 runtime aliases and the moved offsets updated against the `27754565` IL2CPP dump; `g_class_aliases` + `robrun_offsets.h` + `robrun_sdk_offsets.h`; see [docs/OFFSETS.md](docs/OFFSETS.md) |
| Camera | Static re-derived for `27754565`; live on `27672270` | Pose from `BattleCameraModel hxq`: ROT `+0x10`, POS `+0x5C`, Distance `+0x3C`; FOV from CinemachineBrain `+0x90`; decoupled from the local player |
| World discovery | Live on `27672270`; layout unchanged on `27754565` (live check pending) | 3-pass scan; world found immediately after scene change; `world.hint` + adaptive retries; `rlw` first 143 fields unchanged |
| ESP rendering | Verified live on `27672270` only | `nrender=164..241`, `count=170+`, `cam=1`, `camvalid=1`; cleaned players-only profile `nrender=12`; **no live data on `27754565` yet** |
| Aim assist | Live on `27672270`; v1.4.0 hold-key Raw Input fix pending in-game test | Live on `27672270`: `AIM pick id=70384 dx 91.9 -> 66.8 -> 46.0`, bounded steps, `locked=1`. v1.3.0 hard lock + predictor verified offline (7/7 pick tests; closed-loop RMS 0.43–0.85 px vs 0.82–1.52 px baseline). v1.4.0 mirrors mouse buttons from Raw Input and logs `raw=0x..` in `RENDER` |
| Roulette mini-game | Analysed (static) | Server-authoritative: `icf`/`ifg : mew : met` commands via `pfg`/`pfy`, replicated `brq : jja` -> `ybd`, deterministic `nbf.xkzw` -> `nbc.domz`; no client RNG |
| CPU usage without game | Fixed | Scanner idles when no process is attached; attach checks throttled to 1 Hz |
| Latest overlay binary | Built | `vendor/RobRunExternal/dist/RobRun.exe` v1.4.0.0 (2026-12-30; build `27754565` aliases/offsets + Raw Input hold-key fix); packaged in `release/RobRunEnhancer-27754565-v1.4.0.zip` |
| Latest release package | Built | `dist/` (11 files) and `release/RobRunEnhancer-27754565-v1.4.0.zip` (843,955 bytes, SHA-256 `3b5e8361...70184759b0`, 12 files) with `.sha256` sidecar and `VERSION.txt`; elevated CLI `--version` not re-run on 1.4.0 |
| Live match validation of latest fixes | **Done for `27672270` (2026-12-26); not yet run on `27754565`** | `READ ... cam=1`, `RENDER ... camvalid=1`, `WD`, `CAM` and `AIM pick` lines in `%APPDATA%\RobRun\overlay-diag.log` from build `27672270` only |

---

## Architecture

```text
+--------------------------- ROB RUN.exe (x64, IL2CPP) ---------------------------+
|  GameAssembly.dll + global-metadata.dat (metadata v39)                         |
|  WorldModel -> WorldEntitiesModel (roster dictionary at +0x18)                 |
|  BattleModel -> BattleEntitiesModel, BattleCameraModel, updaters               |
+---------------------------------+-----------------------------------------------+
                                  | physical memory reads (kernel)
+---------------------------------v-----------------------------------------------+
| RobRun.sys (mapped via RobRunMapper.exe / kdmapper)                             |
|   \Device\RobRun  ->  \??\RobRun  (Win32: \\.\RobRun)                            |
|   IOCTLs: READ, BATCH, BASE, REGION, DETACH, WRITE, PEB                         |
+---------------------------------+-----------------------------------------------+
                                  | DeviceIoControl
+---------------------------------v-----------------------------------------------+
| RobRun.exe overlay (Win32, x64)                                                 |
|                                                                                 |
|  scan_worker --------> world discovery (3-pass sweep / persisted hint)          |
|  battle_scan_worker --> BattleEntitiesModel, BattleUpdater, AimUpdater          |
|  los_worker ---------> static + runtime LOS geometry snapshot (tri-state)       |
|  ReadThread ---------> snapshot: poses, rigs, markers -> double buffer          |
|  RenderThread -------> D3D11/D2D transparent overlay: ESP + radar + FOV circle  |
|  input path ---------> always-on / hold steer -> SendInput (bounded, cal.)       |
|  WebView2 menu ------> resources/menu.html  <->  rr_config.c (BR_Config)        |
+---------------------------------------------------------------------------------+
```

More detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Repository layout

```text
RobRunEnhancer/
|-- README.md                     <- this file
|-- docs/                         <- deep-dive documentation
|   |-- ARCHITECTURE.md           threads, data flow, components
|   |-- COMPETITION.md            market survey, price comparison sources, positioning
|   |-- OFFSETS.md                build identifiers, aliases, native + managed offsets
|   |-- ENGINEERING_LOG.md        chronological RE notes and root-cause write-ups
|   |-- TESTING.md                offline checks + live validation runbook
|   `-- STATUS.md                 current state, pending work, known caveats
|-- vendor/RobRunExternal/        <- audited upstream project (commit f05eb21) + our patches
|   |-- src/driver/               RobRun.sys kernel driver (425 lines)
|   |-- src/mapper/               kdmapper-based user-mode loader
|   |-- src/shared/rr_abi.h       shared driver <-> overlay IOCTL ABI
|   |-- src/overlay/              overlay sources (rr_game.c, rr_esp.c, rr_aim.c, rr_los*.c, ...)
|   |-- resources/                manifest, icon, menu.html (menu.dat generated at build), version.h
|   |-- offsets/                  generated JSON offset maps (historical builds 26615022 + 27650318); current offsets live in the C headers
|   |-- scripts/                  Install.cmd, RobRunEnhancer.cmd, Uninstall.cmd, map-driver.cmd, run.cmd
|   |-- third_party/webview2/     WebView2 SDK headers + libs
|   `-- build.ps1 / build.cmd     MSVC build entry points (All, Overlay, Driver, Mapper)
|-- site/                         <- static sales website (edit assets/js/config.js; see site/README.md)
|-- server/api/                   <- Vercel functions: status, crypto checkout + on-chain licence, gated download
|-- release/                      <- packaged release zips (gitignored)
|-- tools/                        <- reconnaissance scripts, live probes, elevated helpers
|   |-- memsniff.c, memtool.c, rdprobe.c, regionprobe.c, wprobe.c, wscan.c, wscan2.c
|   |-- rebuild-restart.ps1       stop overlay -> use prebuilt exe -> relaunch with diagnostics
|   |-- map-driver-elevated.ps1   elevated mapper launch + verification
|   |-- after-reboot.ps1          post-reboot security / mapping health-check
|   |-- prep-reboot.ps1           HVCI / vulnerable-driver blocklist preparation
|   |-- _chk_*.bat                single-file compile checks (rr_game.c, rr_esp.c, rr_aim.c)
|   |-- *.py                      IL2CPP dump analysis, field/type matching, xref scripts
|   `-- STATE.md                  early working notes
|-- recon/                        <- evidence: screenshots, probe output, live diagnostic logs
|-- dump/exports.json             app/build metadata used for offset generation
```

Large generated artifacts are intentionally ignored: `dump_new/`, `dump_27754565/` (current IL2CPP dump + decrypted metadata), `dump_27672270/` (previous build), `tools/*.pkl`, `recon/*.bin` (95 MB metadata), build outputs and object files. The untrusted third-party reference repo `vendor/robrun-external-reader/` is also ignored.

---

## Build and run

### Requirements

- Windows 10/11 x64, Steam copy of ROB RUN (appid `4262460`, build `27754565`; the previous live-tested build was `27672270`).
- Visual Studio 2022 Build Tools with the Desktop C++ workload.
- WebView2 Runtime.
- Windows Driver Kit (only if rebuilding `RobRun.sys`).
- For mapping on this machine: HVCI off and the Microsoft vulnerable-driver blocklist disabled (see [Risks and scope](#risks-and-scope)).

### 1. Using a release build (players)

Use the prebuilt archive from [Install in 60 seconds](#install-in-60-seconds-no-build-no-developer-tools) — paid buyers get it on the [success page](https://robrun-enhancer.vercel.app/success.html) after crypto checkout confirms on-chain, friends use the [friends page](https://robrun-enhancer.vercel.app/friends.html), and invited collaborators can use [GitHub Releases](https://github.com/1khvled/RobRunEnhancer/releases/latest). Then:

1. Extract `RobRunEnhancer-27754565-v1.4.0.zip` into its own folder.
2. Double-click `Install.cmd` for the per-user install (copies to `%LOCALAPPDATA%\Programs\RobRunEnhancer`, creates Desktop + Start Menu shortcuts and a Windows uninstall entry) — or run `RobRunEnhancer.cmd` straight from the folder for portable use.
3. Approve the administrator prompt once. The launcher checks/maps the driver (`--driver-check`), starts ROB RUN through Steam if it is not already running, waits for `ROB RUN.exe` and then opens the overlay.
4. Press `F1` in a lobby to open the menu.

Diagnostics flags: `RobRun.exe --version` prints the version and `RobRun.exe --driver-check` verifies the mapped driver (both exit 0 on success). `Uninstall.cmd` removes the install, shortcuts, uninstall entry and optionally `%APPDATA%\RobRun`.

### 2. Developer build

```powershell
cd vendor\RobRunExternal
.\build.cmd -Target Overlay     # fast overlay-only rebuild
.\build.cmd -Target All         # overlay + driver + mapper
.\build.cmd -Target All -Deploy # also assemble dist/
```

Outputs land in `vendor/RobRunExternal/build/{overlay,driver,mapper,memtool}`.
Quick single-file syntax checks used during development: `tools/_chk_game.bat`, `tools/_chk_esp.bat`, `tools/_chk_aim.bat`, `tools/_link_test.bat`.

### 3. Map the driver (once per boot, elevated)

```powershell
Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\Users\Abdelli\Projects\RobRunEnhancer\tools\map-driver-elevated.ps1'
```

Expected result: mapper exit `0`, `\\.\RobRun` device present, `HKLM\SYSTEM\RobRun\RingToken` written. The script writes `tools/map-driver.log`. `RobRun.exe --driver-check` reports `RobRun driver: ready` when the device opens and the ring token loads.

Package a release zip from `dist/` (files, README, VERSION.txt with SHA-256 hashes):

```powershell
.\tools\package-release.ps1
```

### 4. Run

1. Start ROB RUN through Steam.
2. Start `vendor/RobRunExternal/build/overlay/RobRun.exe` elevated (the kernel device is opened by the overlay).
3. Fast rebuild + restart with diagnostics:

```powershell
Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\Users\Abdelli\Projects\RobRunEnhancer\tools\rebuild-restart.ps1'
```

The helper stops any running overlay, builds the overlay, sets `ROBRUN_DIAG=1`, launches it and logs to `tools/rebuild-restart.log`. `tools/launch-overlay.ps1` relaunches the already-built overlay without rebuilding (useful after editing `%APPDATA%\RobRun\RobRun.ini`).

> The helper scripts contain the project path `C:\Users\Abdelli\Projects\RobRunEnhancer`; edit the `$root` line if you clone elsewhere.

### Hotkeys

| Key | Action |
| --- | --- |
| `Ctrl+F1` / `F1` | Toggle WebView2 menu |
| `Ctrl+Insert` / `Insert` | Toggle rendering (ESP / radar / overlay) |
| `Ctrl+F2` / `F2` | Toggle auto-aim on or off (rebindable with `aa_toggle_key`; only while the game or menu is focused) |
| `Ctrl+End` / `End` | Exit overlay |
| Hold `aa_key` (optional) | Hold-to-aim when `aa_auto=0`; with `aa_auto=1` (default) aim assist runs whenever the game window is focused, no key needed |

Hotkeys are delivered through `WM_HOTKEY`, Raw Input, a low-level keyboard hook and a polled fallback with debouncing, so they work with the game focused.

---

## Configuration

Settings live in `%APPDATA%\RobRun\RobRun.ini`; a `RobRun.ini` next to the executable takes precedence. Every field is declared once in `src/overlay/menu_bridge.h` (`BR_SETTINGS`).

| Key | Default | Purpose |
| --- | --- | --- |
| `enabled` | 1 | Master render switch |
| `show_box`, `show_skeleton`, `show_name`, `show_head` | 1 | Player ESP elements |
| `show_armor`, `show_distance`, `show_weapon`, `show_crouch`, `show_health` | mixed | Extra player labels |
| `show_self` | 0 | Draw local player |
| `show_clan`, `show_police` | 1 | Relationship filters |
| `cham_on` | 0 | Skinned player chams |
| `max_distance`, `skel_distance` | 30000, 15000 | Draw distances (game units) |
| `radar_on`, `radar_range`, `radar_world` | 1, 150, 0 | Radar + world markers |
| `show_loot`, `show_loot_nodes`, `loot_tier_*` | 0 / 1 | Loot ESP and rarity filters |
| `show_containers`, `show_doors`, `show_dropped_loot`, `show_vehicle_loot` | 0 | World marker groups |
| `vehicle_chams`, `show_vehicle_markers`, `show_vehicle_occupants` | 0 | Vehicle ESP |
| `aa_on` | 1 | Aim assist master switch (toggled live by `aa_toggle_key` or the menu AUTO-AIM button) |
| `aa_auto` | 1 | Always active while the game is focused (no key hold) |
| `aa_key` | `0x12` (Alt) | Hold-to-aim virtual key used only when `aa_auto=0` |
| `aa_toggle_key` | `0x71` (F2) | Auto-aim on/off hotkey (virtual key code 1-254) |
| `aa_fov_px` | 300 | Acquisition radius in pixels at 1080p reference |
| `aa_smooth` | 2 | 1 = fastest, 10 = smoothest (response 4..22 ms) |
| `aa_aim_cal` | 100 | Mouse counts per reference pixel (100 = 1 count/px) |
| `aa_bone` | 0 | 0 head, 1 neck, 2 chest, 3 pelvis, 4 closest, 5 arms, 6 legs, 7 face, 8 hands, 9 feet |
| `aa_los_on` | 1 | Prefer targets with a clear line of sight (falls back safely) |
| `aa_dist` | 0 | Max aim distance (0 = unlimited) |
| `aa_enemy_only` | 1 | Only target the opposite combat role (cop→robber, robber→cop); citizens, hubbers and teammates skipped |
| `aa_target_clan`, `aa_target_police` | 0 | Include clan / police relationships (used when `aa_enemy_only=0`) |
| `ui_accent`, `ui_bg`, `ui_opacity`, `ui_scale` | theme | WebView2 menu theme and scale (accent 0x4C8DFF, background 0x0A0E16, opacity 82, scale 100; scale range 80–120) |

Current live profile: `aa_on=1`, `aa_auto=1`, `aa_toggle_key=113` (F2), `aa_enemy_only=1`, `aa_smooth=1`, `aa_aim_cal=100`, `aa_fov_px=300`, `aa_key=18`, `aa_bone=0`, `aa_los_on=1`, `aa_closest_first=0`, `aa_target_clan=0`, `aa_target_police=0` (older `RobRun.ini` files without `aa_enemy_only` are migrated to these values on load).

---

## Diagnostics

Diagnostics are **opt-in**: `rr_diag` / `gdiag` return immediately unless `ROBRUN_DIAG=1` is set in the overlay's environment. When enabled they append to:

```text
%APPDATA%\RobRun\overlay-diag.log
```

`tools/rebuild-restart.ps1` enables it automatically. Useful line families:

| Prefix | Meaning |
| --- | --- |
| `INIT` / `WD` | class slots resolved (`kchar`, `kcam`, `kworld`), cached world/camera, battle/views/aim resolution |
| `HINT loaded` / `HINT saved` | persisted world hint validated against live roster, or saved on discovery |
| `WS done` | world sweep finished (regions scanned, chunks, hits, found) |
| `READ` | reader tick: pid, image base, world, discovery state, count, camera validity, FOV |
| `RENDER` | renderer tick: `nrender`, `camvalid`, `aa_on`/`aa_auto`/`aa_key`/`aa_toggle`/`aa_enemy`/`held`/`armed`, foreground / game pid, focus, menu |
| `AIM pick` / `AIM nopick` | target candidate chosen or rejected, projected error, mouse step |
| `losprobe` | LOS tri-state samples |

The validated world hint is cached at `%APPDATA%\RobRun\world.hint` (pid + world address) and re-checked against the live dictionary and character class before use.

---

## Reverse-engineering highlights

| Problem | Root cause | Fix |
| --- | --- | --- |
| World discovery stalled after a few moments | `list_regions()` included mapped read-only images; chunk cap truncated coverage; region list captured once and went stale | Accept private committed writable heap, refresh region list every sweep, 4 MB chunks, 3 passes including all committed readable regions |
| Overlay could not find world after restart | No memory of previous valid world | Persist `world.hint` after validating class word + roster dictionary + at least one live character |
| Aim never engaged | LOS always `UNKNOWN` while battle was unresolved, old filter required `CLEAR` -> every candidate dropped | LOS filter rejects only `BLOCKED`; if LOS-filtered pick fails, retry pick with geometry only |
| Aim felt slow / stepped | 8 ms gate with slow response ramp and low per-step cap | `aim_response_ms = 2 + 2 * smooth` (4..22 ms; 6 ms at smooth 2), dead-zone 0.25 px, per-step limit `max(24, 180 * cal)` |
| Aim required holding a key | Hold-to-aim only (`aa_key`) | `aa_auto` (default 1): `aa_on=1` aims whenever the game window is focused; `aa_key` only used when `aa_auto=0` |
| Roulette outcome controllable? | Client only sends commands and renders replicated data; no client RNG | Not controllable client-side; server-authoritative ([roulette-analysis.md](docs/roulette-analysis.md)) |
| World scan CPU hog when game closed | Scanner kept sweeping without an attached process | Idle loop when `g_rr_pid == 0`, attach checks throttled to 1 Hz |
| Stale Unity GOM entry roots | `RR_UNITY_GOM_RVA 0x2230768` no longer resolves in long-lived processes | Fallback resolution through validated class slots (stale slots rejected), object-graph roots, scene search and full-memory roster validation |
| Steam update `27754565` | All 88 runtime classes renamed again; fields moved in `BattleModel`, `BattleEntitiesModel`, `BattleEntitiesUpdater`, `BattleAimTargetUpdater`, `BattleCameraModel` and voice `kvv`; `RR_CLS_OFF_*` slots are runtime-only | Re-derived all aliases (`swn`, `yer`, `yea`, `pen`, `pct`, `ped`, `hfy`, `hxq`, `aoy`, `rlw`, ...) and moved offsets from the offline IL2CPP dump (`tools/align_27754565.pkl`); stale fast-class slots are validated and rejected, live fallbacks used; **static only, not live-verified** |
| Hold-to-aim mouse button never registered held | ROB RUN captures raw mouse input, so `GetAsyncKeyState` can report the button up while it is physically held | Mirror mouse buttons from Raw Input (`WR` + `WM_INPUT` `RIM_TYPEMOUSE`) in `g_mouse_raw[5]`; `key_held_poll()` ORs it with the system key state; `RENDER` logs `raw=0x..` |
| Steam update `27672270` | Runtime classes renamed and 7 mapped classes changed layout (`Game`, `GameModel`, `BattleModel`, `BattleEntitiesModel`, `BattleEntitiesUpdater`, `BattleAimTargetUpdater`, `BattleCameraModel`) | Re-derived all aliases (`vtt`, `ago`, `agk`, `zdd`, `zxl`, `zxq`, `kuc`, `kjt`, `eqj`, ...), closure aliases (``ga`1``, `xcl`, `gvw`) and offsets; live-verified |
| Camera followed local player | Old camera read local chain; offsets moved in `27672270` | `BattleCameraModel`: `Orientation +0x20`, `Position +0x4C`, `Distance +0x70`; CinemachineBrain FOV `+0x90`, raw pos `+0x100` |
| Menu markup readable in release binary | `menu.html` compiled as plain RCDATA | XOR-obfuscated into generated `menu.dat` (key split between `build.ps1` and `menu_webview.cpp`), decoded only when navigating the embedded page; release scan confirmed no plaintext HTML or source paths |

Full detail and evidence: [docs/ENGINEERING_LOG.md](docs/ENGINEERING_LOG.md) and [docs/OFFSETS.md](docs/OFFSETS.md).

---

## Verification and evidence

### Offline (verified)

- Overlay compiles and links with MSVC; only two pre-existing `C4702` unreachable-code warnings remain in `rr_game.c`.
- **Build `27754565` static re-derivation (2026-12-30):** decrypted `global-metadata.dat` offline (v39), `Il2CppDumper_v39` -> `dump_27754565/dump.cs` (74,648,608 B, 2,149,298 lines); structural old-to-new alignment `tools/align_27754565.pkl` (34,971 pairs); all 88 aliases and moved offsets re-derived and compiled clean; package built (`RobRunEnhancer-27754565-v1.4.0.zip`, 843,955 B, SHA-256 `3b5e8361...70184759b0`). **Not live-verified.**
- **On build `27672270` (historical):** `tools/_cmp_pairs.py` confirmed only the 7 mapped classes listed above changed on `27672270`; every other mapped clean class kept identical field counts and offsets; raw runtime names (including generic arity backticks) were confirmed from `dump_27672270/global-metadata-dec.dat` and parsed into `tools/types_new.pkl`.
- Roulette static analysis (2026-12-26): disassembled `nvr.nva/nvz/nvl.MoveNext`, `pfy.djop`, `zxl.xwye`, `ybd..ctor`, `nbf.xkzw`, `nbc.domz`; RNG call-site scan found no roulette caller. Details in [docs/roulette-analysis.md](docs/roulette-analysis.md).
- Auto-aim rebuild: `RobRun.exe` 2026-12-26 04:25:05 built clean; live `RENDER ... aa_on=1 aa_auto=1 aa_key=0x12 held=0 armed=1` with no key held.
- v1.2.0 full build (`build.ps1 -Target All -Deploy`, exit 0) assembled 11 files in `dist/`; `menu.dat` XOR roundtrip equals `menu.html` (92,758 bytes); elevated CLI `--version` -> `RobRun 1.2.0.0` (exit 0), `--driver-check` -> `RobRun driver: ready` (exit 0).
- Release binary scan: `RobRun.exe` contains no source paths, plaintext HTML, source file names or PDB references (only the XOR key string and window class names); `RobRun.sys` clean; `RobRunMapper.exe` only the upstream `iqvw64e.pdb` reference.
- Website (`site/`) verified in headless Edge at 1366 px and 390 px: single `$21` one-time Full Access plan, no old plan links, no JS errors, no horizontal overflow, no text under 12 px.
- Website + API (2026-12-29, commit `d4f978c`): 113 API checks in the Node harness (0 failures) and 68 headless-Chrome UI checks pass locally with dummy wallets and stubbed chain/price calls; the release archive is validated against `.sha256` and `config.js`. Real paid checkout on production is still pending the real BEP20 wallet + deployment.

### Live on build `27672270` (2026-12-26, pid 10792)

*Historical evidence from build `27672270`. Build `27754565` has not been launched or live-verified.*

- Overlay pid `27584` launched with `ROBRUN_DIAG=1` after rebuilding at `02:44:17`.
- Discovery and camera:
  - `READ t=86600296 ... pid=10792 img=7ff7e5d30000 world=1796e955000 disc=1 count=170 cam=1 fov=60.0`
  - `WD ... gworld=1796e955000 gcam=178f79cfd00 n=9 views=1796f593c40 aim=178e934e690`
  - `CAM ... pos=-26.894,6.165,39.520 rot=-0.0361,-0.9068,0.0793,-0.4125 look=-0.0793,-0.4125,-0.0361,0.9068 dist=5.68 fwd=0.742,-0.174,-0.647 right=-0.657,-0.000,-0.754 up=0.131,0.985,-0.114`
- ESP: local player `[0] kind=PLAYER valid=1 local=1 ... nbones=7`; remote players `nbones=94 rig=1`; `RENDER ... nrender=164..241 camvalid=1 focused=1`.
- Aim assist: `AIM t=86725740 pick id=70384 addr=178ea997a80 dist=60 dx=91.9 dy=-16.3 fov=60.0 dt=64 step=64,-16 ... locked=1`, followed by `dx=66.8 step=64,-18` and `dx=46.0 step=45,-29` — target picking, lock and bounded mouse correction verified live.
- Clean overlay profile: loot/containers/doors/vehicles/radar/skeleton/armor/weapon/head/clan/police/chams disabled; players-only boxes + names + distance. After relaunch the new world `0x178ec70b000` was re-discovered (`READ ... count=12`, all `PLAYER`; `RENDER ... nrender=12 camvalid=1`).

Earlier-build evidence remains in `recon/` (`live_esp1..4.png`, `game_with_overlay.png`). Checklist and commands: [docs/TESTING.md](docs/TESTING.md). Current state: [docs/STATUS.md](docs/STATUS.md).

---

## Risks and scope

- **System security:** mapping this driver on the target machine required disabling HVCI and the Microsoft vulnerable-driver blocklist, plus Defender path/process exclusions. That is a deliberate, recorded trade-off; re-enable protections when not testing.
- **Game account:** ROB RUN uses EAC_EOS. Any cheat / kernel driver carries ban and hardware-ban risk; use only on an account and machine you are willing to lose.
- **No warranty:** this is a research / debugging project. Kernel drivers can bugcheck the machine; mapper and driver were validated on the target machine only.
- **Untrusted third-party code:** all other public RobRun repositories / binaries are treated as untrusted and were never executed. `vendor/robrun-external-reader/` remains on disk but is git-ignored and excluded from the project.
- **Build-specific:** managed offsets target ROB RUN build `27754565` (statically re-derived; the last live-verified build was `27672270`). Game updates will require re-deriving offsets and runtime aliases; see [docs/OFFSETS.md](docs/OFFSETS.md).

---

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - component / thread map and data flow.
- [docs/OFFSETS.md](docs/OFFSETS.md) - build fingerprints, class aliases, managed and native offsets.
- [docs/ENGINEERING_LOG.md](docs/ENGINEERING_LOG.md) - dated findings, probes and root-cause analyses.
- [docs/TESTING.md](docs/TESTING.md) - offline checks and live validation runbook.
- [docs/STATUS.md](docs/STATUS.md) - what is done, what is pending, known caveats.
- [docs/COMPETITION.md](docs/COMPETITION.md) - ROB RUN cheat market survey, price comparison sources, feature gaps and positioning.
- [docs/MARKETING.md](docs/MARKETING.md) - go-to-market plan: market snapshot, channel ranking, 7/30-day calendars, cold-outreach scripts, KPIs, compliance rules (companion: [marketing/README.md](marketing/README.md)).
- [tools/STATE.md](tools/STATE.md) - original early-session state notes (historical).

---

## Credits

- **RobRunExternal** by BrawlsMons (commit `f05eb21`) - base driver, mapper integration, overlay, menu and offset pipeline, used as the audited upstream source.
- **kdmapper** - driver mapping framework vendored under `src/mapper/kdmapper`.
- **Il2CppDumper** - metadata / dump generation tools used during reconnaissance.
- **Microsoft WebView2 SDK** - vendored under `third_party/webview2`.
- **Marketing videos** (`marketing/videos/*`) - music "Drift Phonk Beat By JH" by Johnnie_Holiday (Freesound 704714, CC BY 4.0); fonts Russo One and Chakra Petch (SIL OFL).